from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from orders.models import Order

MONEY = {'max_digits': 10, 'decimal_places': 2}


class Bill(models.Model):
    """
    The bill for one order.

        subtotal - discount = taxable amount
        taxable amount + VAT = grand total

    The amounts are saved on the bill (not only calculated), so a printed
    bill never changes later, even if the VAT rate setting is changed.
    """

    order = models.OneToOneField(Order, on_delete=models.PROTECT, related_name='bill')

    subtotal = models.DecimalField(**MONEY, default=Decimal('0.00'))
    discount_amount = models.DecimalField(**MONEY, default=Decimal('0.00'), validators=[MinValueValidator(0)])
    discount_reason = models.CharField(max_length=200, blank=True)
    discount_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True,
        related_name='discounts_given',
    )
    taxable_amount = models.DecimalField(**MONEY, default=Decimal('0.00'))
    vat_rate = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('13.00'))
    vat_amount = models.DecimalField(**MONEY, default=Decimal('0.00'))
    grand_total = models.DecimalField(**MONEY, default=Decimal('0.00'))

    is_paid = models.BooleanField(default=False)
    paid_at = models.DateTimeField(null=True, blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='bills_created',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Bill #{self.pk} - Order #{self.order_id} - Rs. {self.grand_total}'


class Payment(models.Model):
    """How a bill was paid."""

    class Method(models.TextChoices):
        CASH = 'CASH', 'Cash'
        CARD = 'CARD', 'Card'
        FONEPAY = 'FONEPAY', 'Fonepay'
        ESEWA = 'ESEWA', 'eSewa'
        KHALTI = 'KHALTI', 'Khalti'

    bill = models.ForeignKey(Bill, on_delete=models.PROTECT, related_name='payments')
    method = models.CharField(max_length=10, choices=Method.choices)
    amount = models.DecimalField(**MONEY, validators=[MinValueValidator(0)])
    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='payments_received',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.get_method_display()} Rs. {self.amount} (Bill #{self.bill_id})'
