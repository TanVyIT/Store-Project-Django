from django.contrib import admin
from .models import Product, Category, UserProfile, Order, OrderItem


admin.site.register(Category)
admin.site.register(Order)
admin.site.register(OrderItem)
@admin.register(Product)

class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'created_at') 
    search_fields = ('name',) 
    list_filter = ('created_at',) 