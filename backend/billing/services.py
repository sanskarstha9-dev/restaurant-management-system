"""
The billing rules.

    subtotal - discount = taxable amount
    taxable amount + VAT = grand total
"""

from decimal import ROUND_HALF_UP, Decimal

from django.db import transaction
from django.utils import timezone

from orders.models import Order, OrderChangeLog, OrderItem
from orders.services import fail, lock_open_order, write_log
from restaurant.models import RestaurantProfile

from .models import Bill, Payment


def round_money(amount):
    """Round to 2 decimal places, with half a paisa rounded up."""
    return amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


def percent_of(amount, percent):
    return round_money(amount * percent / 100)


def calculate_totals(subtotal, discount_amount, vat_rate):
    """The bill maths in one place. Returns the three calculated amounts."""
    taxable_amount = subtotal - discount_amount
    vat_amount = percent_of(taxable_amount, vat_rate)
    return {
        'taxable_amount': taxable_amount,
        'vat_amount': vat_amount,
        'grand_total': taxable_amount + vat_amount,
    }


def save_totals(bill):
    """Work out the totals again from the subtotal, discount and VAT rate, and save."""
    totals = calculate_totals(bill.subtotal, bill.discount_amount, bill.vat_rate)
    for field, value in totals.items():
        setattr(bill, field, value)
    bill.save()


def check_no_cancel_waiting(order):
    if order.items.filter(status=OrderItem.Status.CANCEL_REQUESTED).exists():
        fail('Approve or reject the cancel requests on this order first.')


def lock_unpaid_bill(bill_id):
    """Lock the bill's order and return (order, bill). A paid bill can never change."""
    bill = Bill.objects.filter(pk=bill_id).first()
    if bill is None:
        fail('This bill does not exist.')
    order = lock_open_order(bill.order_id)  # stops here if the order is already paid
    bill.refresh_from_db()  # it may have changed while we waited for the lock
    return order, bill


def check_bill_is_up_to_date(order, bill):
    """Staff may have changed the order after the bill was made."""
    check_no_cancel_waiting(order)
    if bill.subtotal != order.subtotal:
        fail('The order changed after this bill was made. Make the bill again.')


@transaction.atomic
def make_bill(order_id, user):
    """
    Make the bill for an open order. If it already has an unpaid bill, that
    bill is updated with the latest items, so there is only one per order.
    """
    order = lock_open_order(order_id)
    check_no_cancel_waiting(order)

    bill = Bill.objects.filter(order=order).first()
    if bill is None:
        bill = Bill(order=order, created_by=user)
    elif bill.discount_amount and bill.subtotal != order.subtotal:
        # The discount was a percentage of the old subtotal, so it is no
        # longer right (and could be over the limit). It must be given again.
        bill.discount_amount = Decimal('0.00')
        bill.discount_reason = ''
        bill.discount_by = None
        write_log(
            order, OrderChangeLog.Action.DISCOUNT,
            'Discount removed because the order changed', user=user,
        )

    bill.subtotal = order.subtotal
    bill.vat_rate = RestaurantProfile.load().vat_rate
    save_totals(bill)
    return bill


@transaction.atomic
def give_discount(bill_id, percent, reason, user):
    """
    Set the discount as a percentage of the subtotal (0 removes it).
    A cashier can only go up to the limit in the settings. The owner has no limit.
    """
    order, bill = lock_unpaid_bill(bill_id)
    check_bill_is_up_to_date(order, bill)

    limit = RestaurantProfile.load().max_cashier_discount
    if not user.is_owner and percent > limit:
        fail(f'A cashier can give at most {limit}% discount. Ask the owner.')

    bill.discount_amount = percent_of(bill.subtotal, percent)
    bill.discount_reason = reason
    bill.discount_by = user if percent else None
    save_totals(bill)

    details = f'{percent}% (Rs. {bill.discount_amount}) - {reason}' if percent else 'Discount removed'
    write_log(order, OrderChangeLog.Action.DISCOUNT, details, user=user)
    return bill


@transaction.atomic
def pay_bill(bill_id, method, user):
    """Record the payment, mark the bill paid and lock the order. This frees the table."""
    order, bill = lock_unpaid_bill(bill_id)
    check_bill_is_up_to_date(order, bill)

    now = timezone.now()
    payment = Payment.objects.create(
        bill=bill, method=method, amount=bill.grand_total, received_by=user,
    )
    bill.is_paid = True
    bill.paid_at = now
    bill.save()

    order.status = Order.Status.PAID
    order.closed_at = now
    order.save()
    write_log(
        order, OrderChangeLog.Action.BILL_PAID,
        f'Rs. {payment.amount} by {payment.get_method_display()}', user=user,
    )
    return bill
