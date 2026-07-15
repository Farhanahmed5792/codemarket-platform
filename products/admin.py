from django.contrib import admin
from .models import DigitalProduct, Transaction, ProductReview

# 🏢 Registering models to display them cleanly inside Django Admin Dashboard
@admin.register(DigitalProduct)
class DigitalProductAdmin(admin.ModelAdmin):
    list_display = ('title', 'seller', 'category', 'price', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'category', 'created_at')
    search_fields = ('title', 'description')
    list_editable = ('is_approved',) # Isse aap direct list se hi click karke approve kar sakte hain!

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('product', 'buyer_name', 'seller', 'total_amount', 'admin_commission', 'seller_earning', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('buyer_name', 'razorpay_payment_id')

@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
