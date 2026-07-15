from django.contrib import admin
from .models import DigitalProduct, Transaction, ProductReview

# ==========================================
# 1. DIGITAL PRODUCT MANAGEMENT PANEL
# ==========================================
@admin.register(DigitalProduct)
class DigitalProductAdmin(admin.ModelAdmin):
    # Live grid display configuration columns
    list_display = ('title', 'seller', 'category', 'price', 'is_approved', 'created_at')
    
    # Left sidebar dynamic data filter blocks
    list_filter = ('is_approved', 'category', 'created_at')
    
    # Top inline instant text search index parameters
    search_fields = ('title', 'description')
    
    # 🔥 QUICK APPROVAL EDIT: Direct single-click approval status activation on the list view screen
    list_editable = ('is_approved',)

# ==========================================
# 2. TRACKING PLATFORM TRANSACTION INVOICES LOG MATRIX
# ==========================================
@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('product', 'buyer_name', 'seller', 'total_amount', 'admin_commission', 'seller_earning', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('buyer_name', 'razorpay_payment_id')

# ==========================================
# 3. VERIFIED CUSTOMERS RATINGS AND USER REVIEWS MANAGEMENT
# ==========================================
@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
