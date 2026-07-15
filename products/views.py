import os
import uuid
from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.db.models import Sum, Q
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponseBadRequest, Http404, HttpResponse
from django.conf import settings
import razorpay

# Core Models and Forms Imports
from .models import DigitalProduct, Transaction, ProductReview
from .forms import ProductUploadForm

# 🚀 Initialize Razorpay Client Dynamically
razorpay_client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

# ==========================================
# 1. UPGRADED SEARCHABLE HOMEPAGE VIEW
# ==========================================
def homepage(request):
    query = request.GET.get('search')
    cat_filter = request.GET.get('category')
    
    # Sirf wahi products dikhenge jo admin se approved hain
    products = DigitalProduct.objects.filter(is_approved=True).order_by('-created_at')
    
    if query:
        products = products.filter(
            Q(title__icontains=query) | 
            Q(description__icontains=query)
        )
        
    if cat_filter:
        products = products.filter(category=cat_filter)
        
    return render(request, 'index.html', {'products': products, 'search_query': query})

# ==========================================
# 2. BRAND NEW BUYER PURCHASES CABINET VIEW
# ==========================================
@login_required
def my_purchases(request):
    purchased_records = Transaction.objects.filter(buyer_name=request.user.username).order_by('-created_at')
    return render(request, 'my_purchases.html', {'purchased_records': purchased_records})

# ==========================================
# 3. UPGRADED PRODUCT DETAIL VIEW (With Star Reviews Logic)
# ==========================================
def product_detail(request, pk):
    product = get_object_or_404(DigitalProduct, pk=pk)
    reviews = product.reviews.all().order_by('-created_at')
    
    # Check karein ki kya logged-in user ne sach mein isse khareeda hai
    can_review = False
    if request.user.is_authenticated:
        can_review = Transaction.objects.filter(buyer_name=request.user.username, product=product).exists()

    # Handle Review Post Submission
    if request.method == 'POST' and request.user.is_authenticated and can_review:
        rating_val = request.POST.get('rating')
        comment_val = request.POST.get('comment')
        if rating_val and comment_val:
            ProductReview.objects.create(
                product=product,
                user=request.user,
                rating=int(rating_val),
                comment=comment_val
            )
            return redirect('product_detail', pk=product.id)

    return render(request, 'detail.html', {'product': product, 'reviews': reviews, 'can_review': can_review})

# ==========================================
# 4. PRODUCT UPLOAD VIEW
# ==========================================
# views.py ke andar upload_product ko isse badal dijiye
# views.py ke andar upload_product ko is system se replace karein
def upload_product(request):
    if request.method == 'POST':
        # request.POST aur request.FILES dono parameters mandatory hain media ke liye
        form = ProductUploadForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            if request.user.is_authenticated:
                product.seller = request.user
            else:
                from django.contrib.auth.models import User
                product.seller = User.objects.first()
            product.save()
            return render(request, 'upload_success.html')
        else:
            # 🔥 THE LIVE LOGGER: Agar form valid nahi hai, toh yeh errors ko terminal pe print kar dega!
            print("--- UPLOAD FORM ERRORS LOG START ---")
            print(form.errors)
            print("--- UPLOAD FORM ERRORS LOG END ---")
            # Errors ko frontend par user ko dikhane ke liye messages system
            messages.error(request, "Failed to upload. Please check form validation constraints.")
    else:
        form = ProductUploadForm()
    return render(request, 'upload.html', {'form': form})


# ==========================================
# 5. INITIATE RAZORPAY PAYMENT WINDOW
# ==========================================
def initiate_payment(request, pk):
    product = get_object_or_404(DigitalProduct, pk=pk)
    amount_in_paise = int(product.price * 100)
    
    notes = {
        'product_id': product.id, 
        'buyer': request.user.username if request.user.is_authenticated else 'Guest Buyer'
    }
    
    razorpay_order = razorpay_client.order.create({
        'amount': amount_in_paise,
        'currency': 'INR',
        'payment_capture': '1',
        'notes': notes
    })
    
    context = {
        'product': product,
        'order_id': razorpay_order['id'],
        'razorpay_key_id': settings.RAZORPAY_KEY_ID,
        'amount': amount_in_paise,
    }
    return render(request, 'checkout.html', context)

# ==========================================
# 6. SECURE SIGNATURE VERIFICATION, 20% CUT & AUTO-EMAIL INVOICE
# ==========================================
@csrf_exempt
def payment_success(request):
    if request.method == "POST":
        payment_id = request.POST.get('razorpay_payment_id', '')
        order_id = request.POST.get('razorpay_order_id', '')
        signature = request.POST.get('razorpay_signature', '')
        
        params_dict = {
            'razorpay_order_id': order_id,
            'razorpay_payment_id': payment_id,
            'razorpay_signature': signature
        }
        
        try:
            # 1. Signature check verify
            razorpay_client.utility.verify_payment_signature(params_dict)
            
            # 2. Fetch order metadata details
            order_details = razorpay_client.order.fetch(order_id)
            product_id = order_details['notes']['product_id']
            buyer_username = order_details['notes']['buyer']
            
            product = DigitalProduct.objects.get(id=product_id)
            
            # 3. 🔥 20% COMMISSION MATHEMATICS
            total_price = Decimal(str(product.price))
            commission_rate = Decimal('0.20')
            
            my_commission = total_price * commission_rate
            seller_share = total_price - my_commission
            
            # 4. Save transaction inside database logs
            Transaction.objects.create(
                product=product,
                buyer_name=buyer_username,
                seller=product.seller,
                total_amount=total_price,
                admin_commission=my_commission,
                seller_earning=seller_share,
                razorpay_payment_id=payment_id
            )
            
            # 5. ✉️ TRIGGER AUTOMATED EMAIL INVOICE TO BUYER
            if request.user.is_authenticated and request.user.email:
                try:
                    subject = f"Your Source Code Order is Ready! 📦 - {product.title}"
                    message = f"Hello {request.user.username},\n\nThank you for purchasing on CodeMarket! Your payment of ₹{product.price} was successful.\n\nYour reference ID is: {payment_id}\n\nYou can instantly download your source code zip file from your 'My Vault' dashboard on the website.\n\nBest regards,\nCodeMarket Team Engine"
                    send_mail(subject, message, settings.EMAIL_HOST_USER, [request.user.email], fail_silently=True)
                except Exception as email_err:
                    print("Email automation script notice:", email_err)
            
            context = {
                'status': 'success', 
                'payment_id': payment_id,
                'commission': my_commission,
                'seller_share': seller_share,
                'product': product
            }
            return render(request, 'payment_status.html', context)
            
        except Exception as e:
            print("System Integrity Error:", e)
            return render(request, 'payment_status.html', {'status': 'failed'})
            
    return HttpResponseBadRequest()

# ==========================================
# 7. THE SECURE ULTRA CONTROLLED DOWNLOAD CONTROLLER
# ==========================================
def download_secure_file(request, token):
    product = get_object_or_404(DigitalProduct, secure_token=token)
    
    if not request.user.is_authenticated:
        return HttpResponse("🔒 Access Denied: Please Login to download files.", status=403)
        
    has_purchased = Transaction.objects.filter(buyer_name=request.user.username, product=product).exists()
    is_authorized = has_purchased or (product.seller == request.user) or request.user.is_superuser
    
    if not is_authorized:
        return HttpResponse("⚠️ Access Denied: Valid purchase invoice reference not found.", status=403)
        
    file_path = product.source_code_zip.path
    if os.path.exists(file_path):
        with open(file_path, 'rb') as fh:
            response = HttpResponse(fh.read(), content_type="application/zip")
            response['Content-Disposition'] = f'attachment; filename={os.path.basename(file_path)}'
            return response
            
    raise Http404("Requested source code package not found on server storage.")

# ==========================================
# 8. SELLER ANALYTICS DASHBOARD
# ==========================================
@login_required
def seller_dashboard(request):
    seller_sales = Transaction.objects.filter(seller=request.user).order_by('-created_at')
    total_sales_count = seller_sales.count()
    
    totals = seller_sales.aggregate(
        gross=Sum('total_amount'),
        commission=Sum('admin_commission'),
        net=Sum('seller_earning')
    )
    
    context = {
        'sales': seller_sales,
        'total_sales_count': total_sales_count,
        'gross_revenue': totals['gross'] or 0.00,
        'platform_cut': totals['commission'] or 0.00,
        'net_earnings': totals['net'] or 0.00,
    }
    return render(request, 'dashboard.html', context)

# ==========================================
# 9. USER ACCESS MANAGEMENT (Sign Up, Log In, Log Out)
# ==========================================
def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('homepage')
    else:
        form = UserCreationForm()
    return render(request, 'signup.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('homepage')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('homepage')
