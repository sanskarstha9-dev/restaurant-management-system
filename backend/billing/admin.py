from django.contrib import admin

from .models import Bill, Payment


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0


@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'subtotal', 'discount_amount', 'vat_amount', 'grand_total', 'is_paid', 'created_at')
    list_filter = ('is_paid',)
    date_hierarchy = 'created_at'
    inlines = [PaymentInline]


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('bill', 'method', 'amount', 'received_by', 'created_at')
    list_filter = ('method',)
    date_hierarchy = 'created_at'
