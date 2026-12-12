"""
The order rules live here, so the views stay short.

Every function that changes an order runs inside transaction.atomic():
either everything is saved (items, tickets and change log) or nothing is.
"""

from django.db import transaction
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
