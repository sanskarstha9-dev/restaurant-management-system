"""
Role-based permissions for the API.

Use them on a view like this:
    permission_classes = [IsOwner]
"""

from rest_framework.permissions import SAFE_METHODS, BasePermission

from .models import User


class HasRole(BasePermission):
    """Base class: allows logged-in users whose role is in allowed_roles."""

    allowed_roles = ()
    message = 'You do not have permission to do this.'

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.role in self.allowed_roles)


class IsOwner(HasRole):
    allowed_roles = (User.Role.OWNER,)


class IsCashier(HasRole):
    allowed_roles = (User.Role.CASHIER,)


class IsOwnerOrCashier(HasRole):
    allowed_roles = (User.Role.OWNER, User.Role.CASHIER)


class IsStaffLogin(HasRole):
    """The shared STAFF login used on the tables screen."""
    allowed_roles = (User.Role.STAFF,)


class ReadOnlyUnlessRole(BasePermission):
    """
    Base class: any logged-in user can read (GET), but only the roles in
    write_roles can create, change or delete.
    """

    write_roles = ()
    message = 'You do not have permission to do this.'

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if request.method in SAFE_METHODS:
            return True
        return user.role in self.write_roles


class IsOwnerOrReadOnly(ReadOnlyUnlessRole):
    """Used for the menu and the profile."""
    write_roles = (User.Role.OWNER,)


class IsOwnerOrCashierOrReadOnly(ReadOnlyUnlessRole):
    """Used for table setup."""
    write_roles = (User.Role.OWNER, User.Role.CASHIER)
