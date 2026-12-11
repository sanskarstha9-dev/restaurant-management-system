from django.contrib import admin

from .models import DiningTable, Order, OrderItem


@admin.register(DiningTable)
class DiningTableAdmin(admin.ModelAdmin):
    list_display = ('name', 'capacity', 'is_active', 'is_occupied')
    list_filter = ('is_active',)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'table', 'guest_count', 'status', 'opened_by', 'created_at', 'subtotal')
    list_filter = ('status', 'table')
    date_hierarchy = 'created_at'
    inlines = [OrderItemInline]
