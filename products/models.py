import uuid  # 👈 Yeh line sabse upar honi chahiye# ... aapka baki ka poora DigitalProduct aur Transaction code niche bilkul waisa hi rahega ...
from django.db import models
from django.contrib.auth.models import User

class DigitalProduct(models.Model):
    CATEGORY_CHOICES = [
        ('website', 'Website Template'),
        ('app', 'Mobile Application'),
        ('source_code', 'Pure Scripts / Codes'),
    ]
    
    seller = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='website')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    
    # 🔥 NEW PRODUCT VISUAL THUMBNAIL / SCREENSHOT FIELD 
    product_thumbnail = models.ImageField(upload_to='thumbnails/', default='thumbnails/default.jpg', blank=True)
    
    source_code_zip = models.FileField(upload_to='source_codes/')
    live_demo_url = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=False)
    secure_token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    def __str__(self):
        return self.title

# (Make sure aapka Transaction class niche pehle ki tarah hi rahe)

# Har transaction ki commission track karne ke liye model
class Transaction(models.Model):
    product = models.ForeignKey(DigitalProduct, on_delete=models.SET_NULL, null=True)
    buyer_name = models.CharField(max_length=150)
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sales')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    
    # 20% commission aapka, 80% seller ka
    admin_commission = models.DecimalField(max_digits=10, decimal_places=2)
    seller_earning = models.DecimalField(max_digits=10, decimal_places=2)
    
    razorpay_payment_id = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Sale: {self.product.title if self.product else 'Deleted Product'} - Commission: ₹{self.admin_commission}"
# 🔥 VERIFIED BUYERS REVIEWS MATRIX MODEL
class ProductReview(models.Model):
    product = models.ForeignKey(DigitalProduct, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.IntegerField(choices=[(i, str(i)) for i in range(1, 6)]) # 1 to 5 Stars
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review by {self.user.username} on {self.product.title} - ⭐ {self.rating}"
