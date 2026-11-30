from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models


class RMSUserManager(UserManager):
    """Same as Django's normal manager, but a superuser is always an Owner."""

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault('role', User.Role.OWNER)
        return super().create_superuser(username, email, password, **extra_fields)


class User(AbstractUser):
    """
    A login account for the system.

    Django's AbstractUser already gives us username, password, first_name,
    last_name, email, is_active and so on. We only add a role.
    """

    class Role(models.TextChoices):
        OWNER = 'OWNER', 'Owner'
        CASHIER = 'CASHIER', 'Cashier'
        STAFF = 'STAFF', 'Staff'  # the one shared login for the tables screen

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.STAFF)

    objects = RMSUserManager()

    def __str__(self):
        return f'{self.username} ({self.get_role_display()})'

    # Small helpers so later code can write "if user.is_owner:"
    @property
    def is_owner(self):
        return self.role == self.Role.OWNER

    @property
    def is_cashier(self):
        return self.role == self.Role.CASHIER

    @property
    def is_staff_login(self):
        # Not called "is_staff" because Django already uses that name
        # for "can open the admin site".
        return self.role == self.Role.STAFF
