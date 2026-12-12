"""
The order rules live here, so the views stay short.

Every function that changes an order runs inside transaction.atomic():
either everything is saved (items, tickets and change log) or nothing is.
"""

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from menu.models import MenuItem

from .models import DiningTable, Order, OrderChangeLog, OrderItem, Ticket, TicketItem

# Food goes on a KOT, drinks go on a BOT.
TICKET_TYPE_FOR_STATION = {
    MenuItem.Station.KITCHEN: Ticket.Type.KOT,
    MenuItem.Station.BAR: Ticket.Type.BOT,
}


def fail(message):
    """Stop and send a 400 error with this message."""
    raise ValidationError({'detail': message})


def write_log(order, action, details='', staff=None, user=None):
    """Add one history line. Give staff (by code) or user (cashier/owner)."""
    OrderChangeLog.objects.create(
        order=order, action=action, details=details[:255], staff_member=staff, user=user,
    )


def lock_free_table(table_id):
    """
    Get a table that can take an order. select_for_update() makes a second
    phone wait, so two staff cannot open the same table at the same moment.
    """
    table = DiningTable.objects.select_for_update().filter(pk=table_id, is_active=True).first()
    if table is None:
        fail('This table does not exist.')
    if table.is_occupied:
        fail(f'{table.name} already has an open order.')
    return table


def lock_open_order(order_id):
    """
    Get an order that may still be changed. A paid or cancelled order is
    locked for good. select_for_update() stops two people changing the same
    order at the same moment, e.g. adding an item while it is being paid.
    """
    order = Order.objects.select_for_update().filter(pk=order_id).first()
    if order is None:
        fail('This order does not exist.')
    if order.is_locked:
        fail(f'This order is {order.get_status_display().lower()}, so it cannot be changed.')
    return order


def create_tickets(order, order_items, action, staff=None, user=None):
    """
    Send the changed items to the kitchen and bar. Makes at most one KOT
    and one BOT, and none for a station that has nothing to do.
    """
    for station, ticket_type in TICKET_TYPE_FOR_STATION.items():
        station_items = [item for item in order_items if item.menu_item.station == station]
        if not station_items:
            continue
        ticket = Ticket.objects.create(
            order=order, ticket_type=ticket_type, created_by_staff=staff, created_by_user=user,
        )
        for item in station_items:
            TicketItem.objects.create(
                ticket=ticket, order_item=item, quantity=item.quantity, action=action,
            )


def save_new_items(order, lines, staff):
    """
    Save new order lines, send them to the kitchen/bar and write the log.
    Each line is a dict: {'menu_item': MenuItem, 'quantity': 2, 'note': ''}
    """
    new_items = []
    for line in lines:
        menu_item = line['menu_item']
        item = OrderItem.objects.create(
            order=order,
            menu_item=menu_item,
            quantity=line['quantity'],
            unit_price=menu_item.price,  # copied, so a later price change does not matter
            note=line.get('note', ''),
            added_by=staff,
        )
        new_items.append(item)
        write_log(
            order, OrderChangeLog.Action.ITEM_ADDED,
            f'{item.quantity} x {menu_item.name}', staff=staff,
        )
    create_tickets(order, new_items, TicketItem.Action.ADD, staff=staff)


@transaction.atomic
def open_order(table_id, guest_count, lines, staff):
    """Open a new order on a free table, with its first items."""
    table = lock_free_table(table_id)
    order = Order.objects.create(table=table, guest_count=guest_count, opened_by=staff)
    write_log(
        order, OrderChangeLog.Action.ORDER_OPENED,
        f'{table.name}, guests: {guest_count}', staff=staff,
    )
    save_new_items(order, lines, staff)
    return order


@transaction.atomic
def add_items(order_id, lines, staff):
    """Add more items to an open order. The new KOT/BOT lists only these items."""
    order = lock_open_order(order_id)
    save_new_items(order, lines, staff)
    return order


@transaction.atomic
def move_table(order_id, new_table_id, staff):
    """Move an open order to another free table."""
    order = lock_open_order(order_id)
    old_table = order.table
    new_table = lock_free_table(new_table_id)
    order.table = new_table
    order.save()
    write_log(
        order, OrderChangeLog.Action.TABLE_MOVED,
        f'{old_table.name} -> {new_table.name}', staff=staff,
    )
    return order


# ----- Cancelling an item: staff ask, then the cashier or owner decides -----

def lock_order_of_item(item_id):
    """Lock the item's order, then return (order, item) with fresh values."""
    item = OrderItem.objects.filter(pk=item_id).first()
    if item is None:
        fail('This order item does not exist.')
    order = lock_open_order(item.order_id)
    item.refresh_from_db()  # it may have changed while we waited for the lock
    return order, item


@transaction.atomic
def request_cancel(item_id, reason, staff):
    """
    Staff ask to remove an item. It was already sent to the kitchen/bar, so
    it stays on the order until the cashier or owner approves.
    """
    order, item = lock_order_of_item(item_id)
    if item.status != OrderItem.Status.ACTIVE:
        fail('A cancel was already requested for this item.')
    item.status = OrderItem.Status.CANCEL_REQUESTED
    item.cancel_reason = reason
    item.cancel_requested_by = staff
    item.save()
    write_log(order, OrderChangeLog.Action.CANCEL_REQUESTED, f'{item} - {reason}', staff=staff)
    return order


@transaction.atomic
def approve_cancel(item_id, user):
    """The cashier or owner says yes: cancel the item and tell the kitchen/bar."""
    order, item = lock_order_of_item(item_id)
    if item.status != OrderItem.Status.CANCEL_REQUESTED:
        fail('There is no cancel request waiting for this item.')
    item.status = OrderItem.Status.CANCELLED
    item.cancel_approved_by = user
    item.save()
    create_tickets(order, [item], TicketItem.Action.CANCEL, user=user)
    write_log(order, OrderChangeLog.Action.ITEM_CANCELLED, f'{item} - {item.cancel_reason}', user=user)

    # If nothing is left, close the order. Otherwise the table would stay
    # occupied with an empty order that can never be billed.
    if not order.items.exclude(status=OrderItem.Status.CANCELLED).exists():
        order.status = Order.Status.CANCELLED
        order.closed_at = timezone.now()
        order.save()
        # An unpaid bill may already have been made. Nobody will pay it now.
        if hasattr(order, 'bill'):
            order.bill.delete()
    return order


@transaction.atomic
def reject_cancel(item_id, user):
    """The cashier or owner says no: the item stays on the order."""
    order, item = lock_order_of_item(item_id)
    if item.status != OrderItem.Status.CANCEL_REQUESTED:
        fail('There is no cancel request waiting for this item.')
    write_log(order, OrderChangeLog.Action.CANCEL_REJECTED, f'{item} - {item.cancel_reason}', user=user)
    item.status = OrderItem.Status.ACTIVE
    item.cancel_reason = ''
    item.cancel_requested_by = None
    item.save()
    return order
