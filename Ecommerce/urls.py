"""
URL configuration for Ecommerce project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from user_app.views import *
from product_app.views import *
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('admin/', admin.site.urls),
    path('signup',Userregistration.as_view(),name="signup"),
    path('otpverify',OtpVerify.as_view(),name="otp"),
    path('login/',Loginuser.as_view(), name="login"),
    path('logout/',Logoutview.as_view(), name="logout"),
    path('forget/',ForgetView.as_view(), name="forget"),
    path('otp/',OtpChk.as_view(), name = "otpc"),
    path('reset/',ResetView.as_view(), name='reset'),
    path('phone/',Phone_number.as_view(), name='phone'),
    path('', Base.as_view(), name="home"),
    path('home', Base.as_view(), name="home"),
    path("products/",ProductList.as_view(), name="list"),
    path("detail/<int:pk>",ProductDetailView.as_view(), name="detail"),
    path('addtocart/<int:pk>',Add_to_cart.as_view(), name='Addtocart'),
    path('cartSum/',Cart_sumView.as_view(), name = 'cartsum'),
    path('remove/<int:pk>', RemoveView.as_view(), name='RemoveItem'),
    path('wishlist/', WishlistView.as_view(), name='wishlist'),
    path('wishlist/<int:pk>', WishlistaddView.as_view(), name='wish'),
    path('wishlist/remove/<int:pk>', WishlistRemoveView.as_view(), name='remove_wishlist'),
    path('wishlist/move-to-cart/<int:pk>', WishlistMoveToCartView.as_view(), name='move_to_cart'),
    path('order/',OrderView.as_view(), name = 'order'),
    path('store/payment_success/',PaymentS.as_view(), name = 'done'),
    path('ordersummery/',Oder_Summery.as_view(), name='ordersummery'),
    path('order/tracking/<int:pk>/', CustomerOrderDetailView.as_view(), name='order_tracking'),

    # Private Admin Dashboard (Staff & Superuser only)
    path('admin-dashboard/login/', AdminLoginView.as_view(), name='admin_login'),
    path('admin-dashboard/logout/', AdminLogoutView.as_view(), name='admin_logout'),
    path('admin-dashboard/', AdminDashboardView.as_view(), name='admin_dashboard'),
    path('admin-dashboard/orders/<int:pk>/', AdminOrderDetailView.as_view(), name='admin_order_detail'),
    path('admin-dashboard/orders/<int:pk>/update-status/', AdminOrderStatusUpdateView.as_view(), name='admin_order_status_update'),
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# if settings.DEBUG:
#     urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


