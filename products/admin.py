from django.contrib import admin

# Register your models here.
from .models import Transaction

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('product', 'buyer_name', 'seller', 'total_amount', 'admin_commission', 'seller_earning', 'created_at')
    list_filter = ('created_at', 'seller')
    search_fields = ('buyer_name', 'razorpay_payment_id')
