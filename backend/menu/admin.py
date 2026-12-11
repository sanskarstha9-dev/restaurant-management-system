from django.contrib import admin

from .models import Category, MenuItem


class MenuItemInline(admin.TabularInline):
    # Lets the owner add/edit items directly on the category page.
    model = MenuItem
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'sort_order', 'is_active')
    list_editable = ('sort_order', 'is_active')
    inlines = [MenuItemInline]


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'station', 'is_available')
    list_editable = ('price', 'is_available')
    list_filter = ('category', 'station', 'is_available')
    search_fields = ('name',)
