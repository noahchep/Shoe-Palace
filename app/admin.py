from django.contrib import admin
from .models import Brand, Category, Shoe, ColorVariant, SizeStock
from orders.models import Order, OrderItem


class SizeStockInline(admin.TabularInline):
    model = SizeStock
    extra = 3

class ColorVariantInline(admin.TabularInline):
    model = ColorVariant
    extra = 1
    show_change_link = True

@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "created_at")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "parent", "slug")
    prepopulated_fields = {"slug": ("name",)}
    list_filter = ("parent",)

@admin.register(Shoe)
class ShoeAdmin(admin.ModelAdmin):
    list_display = ("name", "brand", "category", "gender", "base_price", "is_active")
    list_filter = ("brand", "category", "gender", "is_active")
    search_fields = ("name", "brand__name")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ColorVariantInline]

@admin.register(ColorVariant)
class ColorVariantAdmin(admin.ModelAdmin):
    list_display = ("sku", "shoe", "color", "style", "price", "is_active")
    list_filter = ("is_active", "shoe__brand")
    search_fields = ("sku", "shoe__name", "color")
    inlines = [SizeStockInline]

@admin.register(SizeStock)
class SizeStockAdmin(admin.ModelAdmin):
    list_display = ("variant", "size_system", "size", "stock")
    list_filter = ("size_system",)
    search_fields = ("variant__sku", "size")


# ---- Orders ----

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "full_name", "phone", "total", "status", "created")
    list_filter = ("status",)
    search_fields = ("full_name", "phone", "mpesa_receipt")
    inlines = [OrderItemInline]