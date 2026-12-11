from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from menu.models import MenuItem
from restaurant.models import StaffMember


class DiningTable(models.Model):
    """A table in the restaurant, for example 'T1' or 'Garden 3'."""

    name = models.CharField(max_length=30, unique=True)
    capacity = models.PositiveIntegerField(default=4)
    # Untick to hide a table without deleting it (old orders still point to it).
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def current_order(self):
        """The open order on this table, or None if the table is free."""
        return self.orders.filter(status=Order.Status.OPEN).first()

    @property
    def is_occupied(self):
        return self.orders.filter(status=Order.Status.OPEN).exists()


class Order(models.Model):
    """
    Everything one group of guests orders at a table.
    It stays OPEN while they are eating and becomes PAID when the bill is paid.
    """

    class Status(models.TextChoices):
        OPEN = 'OPEN', 'Open'
        PAID = 'PAID', 'Paid'
        CANCELLED = 'CANCELLED', 'Cancelled'

    # PROTECT: a table that has orders cannot be deleted (hide it instead).
    table = models.ForeignKey(DiningTable, on_delete=models.PROTECT, related_name='orders')
    guest_count = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)
    opened_by = models.ForeignKey(StaffMember, on_delete=models.PROTECT, related_name='orders_opened')
    created_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            # A table can only have ONE open order at a time.
            models.UniqueConstraint(
                fields=['table'],
                condition=models.Q(status='OPEN'),
                name='one_open_order_per_table',
            ),
        ]

    def __str__(self):
        return f'Order #{self.pk} - {self.table}'

    @property
    def is_locked(self):
        """A paid (or cancelled) order cannot be changed any more."""
        return self.status != self.Status.OPEN

    @property
    def subtotal(self):
        """Total of all items that are not cancelled."""
        total = Decimal('0.00')
        for item in self.items.exclude(status=OrderItem.Status.CANCELLED):
            total += item.line_total
        return total


class OrderItem(models.Model):
    """One line of an order, for example '2 x Chicken Steam Momo'."""

    class Status(models.TextChoices):
        ACTIVE = 'ACTIVE', 'Active'
        # Staff asked to remove it; waiting for cashier or owner to approve.
        CANCEL_REQUESTED = 'CANCEL_REQUESTED', 'Cancel requested'
        CANCELLED = 'CANCELLED', 'Cancelled'

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    menu_item = models.ForeignKey(MenuItem, on_delete=models.PROTECT, related_name='order_items')
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    # Copied from the menu when ordered, so old bills stay correct after a price change.
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    note = models.CharField(max_length=200, blank=True)  # e.g. "less spicy"
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    added_by = models.ForeignKey(StaffMember, on_delete=models.PROTECT, related_name='items_added')
    created_at = models.DateTimeField(auto_now_add=True)

    # Filled in when an item is cancelled.
    cancel_reason = models.CharField(max_length=200, blank=True)
    cancel_requested_by = models.ForeignKey(
        StaffMember, on_delete=models.PROTECT, null=True, blank=True, related_name='cancels_requested',
    )
    cancel_approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True,
        related_name='cancels_approved',
    )

    class Meta:
        ordering = ['created_at', 'id']

    def __str__(self):
        return f'{self.quantity} x {self.menu_item.name}'

    def save(self, *args, **kwargs):
        # If no price was given, take today's menu price.
        if self.unit_price is None:
            self.unit_price = self.menu_item.price
        super().save(*args, **kwargs)

    @property
    def line_total(self):
        return self.unit_price * self.quantity
