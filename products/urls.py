from django.urls import path
from . import views

urlpatterns = [
    # 🌐 Main Pages Routing (Yeh delete ho gaye the, ab wapas aa gaye hain)
    path('', views.homepage, name='homepage'),                                     # http://127.0.0.1:8000/
    path('upload/', views.upload_product, name='upload_product'),                   # http://127.0.0
    path('product/<int:pk>/', views.product_detail, name='product_detail'),         # http://127.0.0
    path('dashboard/', views.seller_dashboard, name='seller_dashboard'),           # http://127.0.0
    path('my-purchases/', views.my_purchases, name='my_purchases'),                 # http://127.0.0
    
    # 💳 Demo Instant Checkout / Payment Core Routing
    path('checkout/<int:pk>/', views.initiate_payment, name='initiate_payment'),   # http://127.0.0

    # 🔑 User Security / Access Management Routing
    path('signup/', views.signup_view, name='signup'),                             # http://127.0.0
    path('login/', views.login_view, name='login'),                               # http://127.0.0
    path('logout/', views.logout_view, name='logout'),                             # http://127.0.0
]
