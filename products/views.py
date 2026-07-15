from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.db.models import Sum
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponseBadRequest
from django.conf import settings
from decimal import Decimal
import razorpay

from .models import DigitalProduct, Transaction
from .forms import ProductUploadForm

# 🚀 Initialize the official Razorpay SDK Client dynamically using settings variables
razorpay_client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

# ==========================================
# 1. HOMEPAGE VIEW
# ==========================================
from django.db.models import Q # Multi-field database matching parameters optimization ke liye

# 1. UPGRADED SEARCHABLE HOMEPAGE VIEW
def homepage(request):
    query = request.GET.get('search')
    products = DigitalProduct.objects.filter(is_approved=True).order_by('-created_at')
    
    # Agar user ne search bar mein kuch type kiya hai
    if query:
        products = products.filter(
            Q(title__icontains=query) | 
            Q(description__icontains=query) |
            Q(category__icontains=query)
        )
        
    return render(request, 'index.html', {'products': products, 'search_query': query})

# 2. BRAND NEW BUYER PURCHASES CABINET VIEW
@login_required
def my_purchases(request):
    # Logged-in user ne jo bhi transactions ki hain unka log fetch karna
    purchased_records = Transaction.objects.filter(buyer_name=request.user.username).order_by('-created_at')
    return render(request, 'my_purchases.html', {'purchased_records': purchased_records})

# ==========================================
# 2. PRODUCT DETAIL VIEW
# ==========================================
def product_detail(request, pk):
    product = get_object_or_404(DigitalProduct, pk=pk)
    return render(request, 'detail.html', {'product': product})

# ==========================================
# 3. PRODUCT UPLOAD VIEW
# ==========================================
def upload_product(request):
    if request.method == 'POST':
        form = ProductUploadForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            if request.user.is_authenticated:
                product.seller = request.user
            else:
                from django.contrib.auth.models import User
                product.seller = User.objects.first()
            product.save()
            return redirect('homepage')
    else:
        form = ProductUploadForm()
    return render(request, 'upload.html', {'form': form})

# ==========================================
# 4. INITIATE RAZORPAY PAYMENT WINDOW
# ==========================================
def initiate_payment(request, pk):
    product = get_object_or_404(DigitalProduct, pk=pk)
    
    # Razorpay expects amounts in minimum denominations (Paise = INR * 100)
    amount_in_paise = int(product.price * 100)
    
    # Pack parameters inside context mapping note dictionaries
    notes = {
        'product_id': product.id, 
        'buyer': request.user.username if request.user.is_authenticated else 'Guest Buyer'
    }
    
    # Request an official unique order identifier structure from Razorpay servers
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
# 5. SECURE SIGNATURE VERIFICATION & 20% COMMISSION LOGIC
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
            # 1. Authentic cryptographical server signature check validation
            razorpay_client.utility.verify_payment_signature(params_dict)
            
            # 2. Extract metadata references from order notes array
            order_details = razorpay_client.order.fetch(order_id)
            product_id = order_details['notes']['product_id']
            buyer_username = order_details['notes']['buyer']
            
            product = DigitalProduct.objects.get(id=product_id)
            
            # 3. 🔥 PLATFORM CUT MATHEMATICS SYSTEM (Your 20% Fee calculation)
            total_price = Decimal(str(product.price))
            commission_rate = Decimal('0.20')
            
            my_commission = total_price * commission_rate
            seller_share = total_price - my_commission
            
            # 4. Save historical logs within database architecture 
            Transaction.objects.create(
                product=product,
                buyer_name=buyer_username,
                seller=product.seller,
                total_amount=total_price,
                admin_commission=my_commission,
                seller_earning=seller_share,
                razorpay_payment_id=payment_id
            )
            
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
# 6. SELLER ANALYTICS Dashboard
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
# 7. USER ACCESS MANAGEMENT (Sign Up, Log In, Log Out)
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
