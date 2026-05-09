from django.contrib import admin
from .models import Product, Order, OrderItem

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display  = ['name', 'category', 'price', 'stock', 'is_active']
    list_filter   = ['category', 'is_active']
    search_fields = ['name', 'barcode']
    ordering      = ['name']

class OrderItemInline(admin.TabularInline):
    model  = OrderItem
    extra  = 1
    fields = ['product', 'quantity', 'unit_price']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    # លុប 'cashier' ចេញពី list_display
    list_display  = ['pk', 'status','cashier', 'created_at'] 
    list_filter   = ['status']
    # លុប 'cashier' ចេញពី search_fields
    search_fields = ['notes'] 
    ordering      = ['-created_at']
    inlines       = [OrderItemInline]