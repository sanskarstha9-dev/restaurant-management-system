"""
Fill the database with a sample menu, so we have data to test with.

Run it with:
    python manage.py load_sample_menu

It is safe to run more than once: items that already exist are left alone.
"""

from decimal import Decimal

from django.core.management.base import BaseCommand

from menu.models import Category, MenuItem

KITCHEN = MenuItem.Station.KITCHEN
BAR = MenuItem.Station.BAR

# category name -> list of (item name, price, station, description)
SAMPLE_MENU = {
    'Momo': [
        ('Chicken Steam Momo', '220', KITCHEN, '10 pieces with tomato achar'),
        ('Buff Steam Momo', '200', KITCHEN, '10 pieces with tomato achar'),
        ('Veg Steam Momo', '170', KITCHEN, '10 pieces with tomato achar'),
        ('Chicken Jhol Momo', '250', KITCHEN, 'Momo in spicy sesame soup'),
        ('Chicken C. Momo', '280', KITCHEN, 'Fried momo in chilli sauce'),
    ],
    'Noodles & Rice': [
        ('Chicken Chowmein', '200', KITCHEN, ''),
        ('Veg Chowmein', '160', KITCHEN, ''),
        ('Chicken Fried Rice', '230', KITCHEN, ''),
        ('Thakali Khana Set (Chicken)', '450', KITCHEN, 'Rice, dal, chicken curry, saag, achar'),
        ('Thakali Khana Set (Veg)', '350', KITCHEN, 'Rice, dal, tarkari, saag, achar'),
    ],
    'Snacks': [
        ('Chicken Sekuwa', '350', KITCHEN, 'Grilled chicken with beaten rice'),
        ('Chicken Chilli', '320', KITCHEN, ''),
        ('French Fries', '150', KITCHEN, ''),
        ('Peanut Sadeko', '180', KITCHEN, ''),
    ],
    'Hot Drinks': [
        ('Milk Tea', '40', BAR, ''),
        ('Black Tea', '30', BAR, ''),
        ('Black Coffee', '80', BAR, ''),
        ('Milk Coffee', '100', BAR, ''),
    ],
    'Cold Drinks': [
        ('Coke', '80', BAR, '250 ml bottle'),
        ('Sprite', '80', BAR, '250 ml bottle'),
        ('Sweet Lassi', '120', BAR, ''),
        ('Mineral Water', '30', BAR, '1 litre'),
    ],
    'Beer': [
        ('Gorkha Beer', '550', BAR, '650 ml bottle'),
        ('Tuborg', '600', BAR, '650 ml bottle'),
    ],
    'Desserts': [
        ('Ice Cream', '150', KITCHEN, 'Vanilla or chocolate'),
        ('Gulab Jamun', '100', KITCHEN, '2 pieces'),
    ],
}


class Command(BaseCommand):
    help = 'Load a sample menu (categories and items) for testing.'

    def handle(self, *args, **options):
        created_items = 0
        for position, (category_name, items) in enumerate(SAMPLE_MENU.items(), start=1):
            category, _ = Category.objects.get_or_create(
                name=category_name,
                defaults={'sort_order': position},
            )
            for name, price, station, description in items:
                _, created = MenuItem.objects.get_or_create(
                    category=category,
                    name=name,
                    defaults={
                        'price': Decimal(price),
                        'station': station,
                        'description': description,
                    },
                )
                if created:
                    created_items += 1

        self.stdout.write(self.style.SUCCESS(f'Sample menu loaded ({created_items} new items).'))
