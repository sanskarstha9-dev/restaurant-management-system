from django.contrib.auth.hashers import PBKDF2PasswordHasher


class StaffCodeHasher(PBKDF2PasswordHasher):
    """
    A faster hash, used only for the 4-digit staff codes.

    Django's normal password hash is slow on purpose (about one second here).
    A code is checked against every staff member each time a table is tapped,
    so with 10 staff that would take up to 10 seconds. Login passwords still
    use the normal slow hash.
    """

    algorithm = 'staff_code'
    iterations = 20_000
