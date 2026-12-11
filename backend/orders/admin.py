from django.contrib import admin

from .models import DiningTable, Order, OrderChangeLog, OrderItem, Ticket, TicketItem


@admin.register(DiningTable)
class DiningTableAdmin(admin.ModelAdmin):
    list_display = ('name', 'capacity', 'is_active', 'is_occupied')
    list_filter = ('is_active',)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


class OrderChangeLogInline(admin.TabularInline):
    # The history is read-only: it should never be edited by hand.
    model = OrderChangeLog
    extra = 0
    can_delete = False
    readonly_fields = ('action', 'details', 'staff_member', 'user', 'created_at')

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'table', 'guest_count', 'status', 'opened_by', 'created_at', 'subtotal')
    list_filter = ('status', 'table')
    date_hierarchy = 'created_at'
    inlines = [OrderItemInline, OrderChangeLogInline]


class TicketItemInline(admin.TabularInline):
    model = TicketItem
    extra = 0


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('id', 'ticket_type', 'order', 'created_at', 'is_done')
    list_filter = ('ticket_type', 'is_done')
    inlines = [TicketItemInline]


@admin.register(OrderChangeLog)
class OrderChangeLogAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'order', 'action', 'details', 'done_by')
    list_filter = ('action',)
