from decimal import Decimal

from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class StaffMember(models.Model):
    """
    A waiter/waitress. They do not have their own login.
    They use the shared STAFF login and type their personal 4-digit code
    when they tap a table, so every order action is saved under their name.

    The code is stored as a hash (like a password), never as plain digits.
    """

    name = models.CharField(max_length=100)
    code_hash = models.CharField(max_length=128)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='staff_members_created',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    @staticmethod
    def validate_code(code):
        """A code must be exactly 4 digits, for example '0427'."""
        if not (isinstance(code, str) and len(code) == 4 and code.isascii() and code.isdigit()):
            raise ValidationError('The staff code must be exactly 4 digits.')

    def set_code(self, code):
        """Check the code is valid and not used by another active staff member, then hash it."""
        self.validate_code(code)
        others = StaffMember.objects.filter(is_active=True).exclude(pk=self.pk)
        if any(other.check_code(code) for other in others):
            raise ValidationError('This code is already used by another staff member.')
        self.code_hash = make_password(code, hasher='staff_code')

    def check_code(self, code):
        """True if the given code matches this staff member's code."""
        return check_password(code, self.code_hash)

    @classmethod
    def find_by_code(cls, code):
        """Return the active staff member with this code, or None."""
        for member in cls.objects.filter(is_active=True):
            if member.check_code(code):
                return member
        return None


class RestaurantProfile(models.Model):
    """
    The restaurant's details and settings. There is only ever ONE row.
    Use RestaurantProfile.load() to get it.
    """

    name = models.CharField(max_length=150, default='My Restaurant')
    address = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    pan_number = models.CharField('PAN/VAT number', max_length=20, blank=True)
    opening_hours = models.CharField(max_length=100, blank=True)
    about = models.TextField(blank=True)

    # Billing settings (percentages)
    vat_rate = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal('13.00'),
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    max_cashier_discount = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal('10.00'),
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Restaurant profile'
        verbose_name_plural = 'Restaurant profile'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        # Always use id 1, so there can never be a second row.
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        """Get the single profile row, creating it with defaults the first time."""
        profile, _ = cls.objects.get_or_create(pk=1)
        return profile
