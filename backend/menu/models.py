from django.core.validators import MinValueValidator
from django.db import models


class Category(models.Model):
    """A section of the menu, for example 'Momo', 'Drinks' or 'Desserts'."""

    name = models.CharField(max_length=100, unique=True)
    # Smaller numbers are shown first on the menu.
    sort_order = models.PositiveIntegerField(default=0)
    # A hidden category (and its items) is not shown on the menu.
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['sort_order', 'name']
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.name


class MenuItem(models.Model):
    """One dish or drink that can be ordered."""

    class Station(models.TextChoices):
        # Where the item is made. This decides if it goes on a KOT or a BOT.
        KITCHEN = 'KITCHEN', 'Kitchen'
        BAR = 'BAR', 'Bar'

    # PROTECT: a category that still has items cannot be deleted.
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='items')
    name = models.CharField(max_length=150)
    description = models.CharField(max_length=255, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    station = models.CharField(max_length=10, choices=Station.choices, default=Station.KITCHEN)
    # Untick when the item has run out for the day.
    is_available = models.BooleanField(default=True)

    class Meta:
        ordering = ['category__sort_order', 'category__name', 'name']
        constraints = [
            # The same name cannot appear twice in one category.
            models.UniqueConstraint(fields=['category', 'name'], name='unique_item_name_per_category'),
        ]

    def __str__(self):
        return f'{self.name} (Rs. {self.price})'
