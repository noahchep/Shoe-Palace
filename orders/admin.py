from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('name', 'color', 'size', 'price', 'quantity')


class OrderAdmin(admin.ModelAdmin):
    # Changed 'created_at' to 'created' here
    list_display = ('id', 'full_name', 'phone', 'delivery_location', 'total', 'status', 'created')

    # Changed 'created_at' to 'created' here
    list_filter = ('status', 'created')

    search_fields = ('full_name', 'phone', 'delivery_location', 'mpesa_receipt')
    fieldsets = (
        ('Customer Info', {
            'fields': ('full_name', 'phone', 'delivery_location')
        }),
        ('Order Details', {
            'fields': ('total', 'status', 'mpesa_checkout_id', 'mpesa_receipt', 'result_desc')
        }),
    )
    inlines = [OrderItemInline]


admin.site.register(Order, OrderAdmin)