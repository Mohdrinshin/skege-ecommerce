from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import View, FormView
from product_app.models import *
from product_app.forms import *
from django.conf import settings
from django.http import JsonResponse, HttpResponseForbidden
from django.urls import reverse
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.core.paginator import Paginator
from django.utils import timezone
from django.db.models import Q, Sum
from functools import wraps
from decimal import Decimal
import razorpay

class ProductList(View):

    def get(self,request):

        query = request.GET.get('q')

        if query:

            if ProductModel.objects.filter(title__iexact = query):

                products  = ProductModel.objects.filter(title__iexact = query)  

                return render(request,'products.html',{'products':products,'query':query})
            
            if BrandModel.objects.filter(brand_name__iexact = query):

                products = ProductModel.objects.filter(brand_object__brand_name = query)

                return render(request,'products.html',{'products':products,'query':query})
            
            if SizeModel.objects.filter(size__iexact = query):

                products = ProductModel.objects.filter(size_object__size = query)

                return render(request,'products.html',{'products':products,'query':query})
            
            if TagModel.objects.filter(tage_name__iexact = query):

                products = ProductModel.objects.filter(tag_object__tage_name = query)

                return render(request,'products.html',{'products':products,'query':query})


        products = ProductModel.objects.all()

        return render(request,'products.html',{'products':products})
    
class ProductDetailView(View):

    def get(self,request,**kwargs):

        id = kwargs.get('pk')

        Detail_product = get_object_or_404(ProductModel, id=id)

        return render(request,"detail.html",{'Detail_product':Detail_product})

class Add_to_cart(View):

    def post(self, request, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.POST.get('ajax'):
                return JsonResponse({'status': 'login_required', 'login_url': f"{reverse('login')}?next={request.path}"}, status=401)
            return redirect(f"{reverse('login')}?next={request.path}")

        id = kwargs.get('pk')
        product_id = get_object_or_404(ProductModel, id=id)

        size_object = request.POST.get('size_id')
        if size_object:
            size = get_object_or_404(SizeModel, id=size_object)
        else:
            size = product_id.size_object.first()
            if not size:
                size, _ = SizeModel.objects.get_or_create(size="Standard")

        try:
            quantity = int(request.POST.get('quantity') or 1)
        except (ValueError, TypeError):
            quantity = 1

        user_object, _ = Cart.objects.get_or_create(cart_id=request.user)

        cart_item, created = CartItem.objects.get_or_create(
            cart_object=user_object,
            product_object=product_id,
            Size_object=size,
            is_ordered=False,
            defaults={'quantity': quantity}
        )
        if not created:
            cart_item.quantity += quantity
            cart_item.save()

        if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.POST.get('ajax'):
            cart_count = CartItem.objects.filter(cart_object=user_object, is_ordered=False).count()
            return JsonResponse({
                'status': 'success',
                'message': f"{product_id.title} added to bag",
                'cart_count': cart_count
            })

        return redirect('cartsum')

class Cart_sumView(View):

    def get(self,request):

        if not request.user.is_authenticated:
            return redirect('login')

        user_object, created = Cart.objects.get_or_create(cart_id = request.user)

        CartSumm=CartItem.objects.filter(cart_object = user_object, is_ordered = False)

        total = CartSumm.count()

        print(total)

        total_sum = sum(i.ItemTotal for i in CartSumm)


        return render(request,"cartsum.html",{'CartSumm':CartSumm,'total':total,'total_sum':total_sum,'total_price':total_sum + 10})
    
class RemoveView(View):

    def get(self,request,**kwargs):

        id = kwargs.get('pk')

        product = get_object_or_404(CartItem, id=id)

        product.delete()

        return redirect('cartsum')

class WishlistaddView(View):

    def get(self, request, **kwargs):
        return redirect('wishlist')

    def post(self, request, **kwargs):
        if not request.user.is_authenticated:
            login_url = f"{reverse('login')}?next={request.META.get('HTTP_REFERER', reverse('wishlist'))}"
            if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.POST.get('ajax'):
                return JsonResponse({'status': 'login_required', 'login_url': login_url}, status=401)
            return redirect(login_url)

        id = kwargs.get('pk')
        item = get_object_or_404(ProductModel, id=id)

        user_wishlist, _ = Wishlist.objects.get_or_create(user=request.user)

        # Toggle item in wishlist to prevent duplicate entries
        existing = WishlistItem.objects.filter(user_wishlist=user_wishlist, product_wishlist=item).first()
        if existing:
            existing.delete()
            action = 'removed'
            is_wishlisted = False
        else:
            WishlistItem.objects.create(user_wishlist=user_wishlist, product_wishlist=item)
            action = 'added'
            is_wishlisted = True

        count = WishlistItem.objects.filter(user_wishlist=user_wishlist).count()

        if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.POST.get('ajax'):
            return JsonResponse({
                'status': 'success',
                'action': action,
                'is_wishlisted': is_wishlisted,
                'wishlist_count': count,
                'product_id': item.id,
                'title': item.title
            })

        next_url = request.POST.get('next') or request.META.get('HTTP_REFERER') or reverse('wishlist')
        return redirect(next_url)

class WishlistView(View):

    def get(self, request):
        if not request.user.is_authenticated:
            return redirect(f"{reverse('login')}?next={reverse('wishlist')}")

        user_wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
        wishlist_items = WishlistItem.objects.filter(user_wishlist=user_wishlist).select_related(
            'product_wishlist',
            'product_wishlist__brand_object',
            'product_wishlist__category_object'
        ).order_by('-created_date')

        return render(request, "wishlist.html", {
            'wishlist_items': wishlist_items,
            'total_items': wishlist_items.count()
        })

class WishlistRemoveView(View):

    def remove(self, request, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')

        id = kwargs.get('pk')
        user_wishlist = Wishlist.objects.filter(user=request.user).first()
        if user_wishlist:
            # Look up by WishlistItem id or by ProductModel id
            item = WishlistItem.objects.filter(user_wishlist=user_wishlist, id=id).first() or \
                   WishlistItem.objects.filter(user_wishlist=user_wishlist, product_wishlist_id=id).first()
            if item:
                item.delete()

        count = WishlistItem.objects.filter(user_wishlist=user_wishlist).count() if user_wishlist else 0

        if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('ajax') or request.POST.get('ajax'):
            return JsonResponse({'status': 'success', 'action': 'removed', 'wishlist_count': count})

        next_url = request.POST.get('next') or request.META.get('HTTP_REFERER') or reverse('wishlist')
        return redirect(next_url)

    def get(self, request, **kwargs):
        return self.remove(request, **kwargs)

    def post(self, request, **kwargs):
        return self.remove(request, **kwargs)

class WishlistMoveToCartView(View):

    def post(self, request, **kwargs):
        if not request.user.is_authenticated:
            return redirect(f"{reverse('login')}?next={reverse('wishlist')}")

        product_id = kwargs.get('pk')
        product = get_object_or_404(ProductModel, id=product_id)

        user_cart, _ = Cart.objects.get_or_create(cart_id=request.user)

        size_id = request.POST.get('size_id')
        if size_id:
            size = get_object_or_404(SizeModel, id=size_id)
        else:
            size = product.size_object.first()
            if not size:
                size, _ = SizeModel.objects.get_or_create(size="Standard")

        try:
            quantity = int(request.POST.get('quantity') or 1)
        except (ValueError, TypeError):
            quantity = 1

        cart_item, created = CartItem.objects.get_or_create(
            cart_object=user_cart,
            product_object=product,
            Size_object=size,
            is_ordered=False,
            defaults={'quantity': quantity}
        )
        if not created:
            cart_item.quantity += quantity
            cart_item.save()

        # Remove from wishlist once moved to shopping cart
        user_wishlist = Wishlist.objects.filter(user=request.user).first()
        if user_wishlist:
            WishlistItem.objects.filter(user_wishlist=user_wishlist, product_wishlist=product).delete()

        if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.POST.get('ajax'):
            cart_count = CartItem.objects.filter(cart_object=user_cart, is_ordered=False).count()
            wish_count = WishlistItem.objects.filter(user_wishlist=user_wishlist).count() if user_wishlist else 0
            return JsonResponse({
                'status': 'success',
                'message': f"{product.title} moved to bag",
                'cart_count': cart_count,
                'wishlist_count': wish_count
            })

        return redirect('cartsum')
    
class OrderView(FormView):

    form_class = OrderForm
    template_name = "order.html"

    def get(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')

        ordered_user, _ = Cart.objects.get_or_create(cart_id=request.user)
        ordered_items = CartItem.objects.filter(cart_object=ordered_user, is_ordered=False)

        if not ordered_items.exists():
            return redirect('cartsum')

        total_sum = sum(i.ItemTotal for i in ordered_items)
        shipping_fee = Decimal('10.00')
        total_price = total_sum + shipping_fee

        # Pre-populate saved address and phone from customer profile
        initial_data = {}
        if request.user.address:
            initial_data['address'] = request.user.address
        if request.user.phone_number:
            initial_data['phoneNumber'] = request.user.phone_number

        form_instance = self.form_class(initial=initial_data)

        return render(request, self.template_name, {
            'form': form_instance,
            'items': ordered_items,
            'total_sum': total_sum,
            'shipping_fee': shipping_fee,
            'total_price': total_price,
            'saved_address': request.user.address,
            'saved_phone': request.user.phone_number,
        })

    def post(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')

        ordered_user, _ = Cart.objects.get_or_create(cart_id=request.user)
        ordered_items = CartItem.objects.filter(cart_object=ordered_user, is_ordered=False)

        # Prevent duplicate or empty order creation
        if not ordered_items.exists():
            return redirect('cartsum')

        form_data = request.POST
        form_instance = self.form_class(form_data)

        if form_instance.is_valid():
            order_Object = form_instance.save(commit=False)
            order_Object.customer = request.user
            order_Object.save()

            # Persist address & phone in database for future reuse
            new_address = form_instance.cleaned_data.get('address')
            new_phone = form_instance.cleaned_data.get('phoneNumber')
            update_fields = []
            if new_address and new_address != request.user.address:
                request.user.address = new_address
                update_fields.append('address')
            if new_phone and new_phone != request.user.phone_number:
                request.user.phone_number = new_phone
                update_fields.append('phone_number')
            if update_fields:
                request.user.save(update_fields=update_fields)

            for i in ordered_items:
                OrderItem.objects.create(
                    order_object=order_Object,
                    product_object=i.product_object,
                    size_object=i.Size_object,
                    quantity=i.quantity,
                    price=i.ItemTotal,
                )
                i.is_ordered = True
                i.save()

            items = OrderItem.objects.filter(order_object=order_Object)
            total_amount = sum([float(i.price) for i in items])
            total_amount_paise = int((total_amount + 10) * 100) # rupees to paise, including shipping

            if order_Object.payment_option == 'ONLINE':
                client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
                data = {
                    "amount": total_amount_paise,
                    "currency": "INR",
                    "receipt": f"order_rcptid_{order_Object.id}"
                }
                payment = client.order.create(data=data)

                if payment:
                    order_Object.order_id = payment.get('id')
                    order_Object.is_paid = False
                    order_Object.order_status = 'PLACED'
                    order_Object.save()

                    return render(request, 'razorpay_checkout.html', {
                        'order': order_Object,
                        'order_id': order_Object.order_id,
                        'amount': total_amount_paise,
                        'amount_in_rupees': total_amount + 10,
                        'items': items,
                        'razorpay_key_id': settings.RAZORPAY_KEY_ID
                    })

            elif order_Object.payment_option == "COD":
                order_Object.is_paid = False
                order_Object.order_status = 'PLACED'
                order_Object.save()
                return render(request, 'cod.html', {'order': order_Object})

        total_sum = sum(i.ItemTotal for i in ordered_items)
        shipping_fee = Decimal('10.00')
        return render(request, self.template_name, {
            'form': form_instance,
            'items': ordered_items,
            'total_sum': total_sum,
            'shipping_fee': shipping_fee,
            'total_price': total_sum + shipping_fee,
            'saved_address': request.user.address,
            'saved_phone': request.user.phone_number,
        })


class Oder_Summery(View):

    def get(self, request):
        if not request.user.is_authenticated:
            return redirect('login')

        user_orders = OrederModel.objects.filter(customer=request.user).order_by('-created_date')
        order_details = []
        for order in user_orders:
            items = OrderItem.objects.filter(order_object=order)
            total_price = sum(float(item.price) for item in items)
            order_details.append({
                'order': order,
                'items': items,
                'total_price': total_price,
            })

        return render(request, "oderSummery.html", {"order_details": order_details})


class PaymentS(View):

    def get(self, request):
        # Prevent staying on empty page; redirect to home page
        return redirect('home')

    def post(self, request):
        payment_id = request.POST.get('razorpay_payment_id')
        order_id = request.POST.get('razorpay_order_id')
        signature = request.POST.get('razorpay_signature')

        if not order_id or not payment_id:
            return JsonResponse({'status': 'failed', 'message': 'Payment details missing.'}, status=400)

        order = get_object_or_404(OrederModel, order_id=order_id)

        # Prevent duplicate payment processing
        if order.is_paid:
            return JsonResponse({'status': 'success', 'redirect_url': reverse('home')})

        # Verify payment signature if present
        if signature:
            try:
                client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
                client.utility.verify_payment_signature({
                    'razorpay_order_id': order_id,
                    'razorpay_payment_id': payment_id,
                    'razorpay_signature': signature
                })
            except razorpay.errors.SignatureVerificationError:
                return JsonResponse({'status': 'failed', 'message': 'Payment signature verification failed.'}, status=400)
            except Exception as e:
                return JsonResponse({'status': 'failed', 'message': 'Payment verification error.'}, status=400)

        # Confirm payment in database
        order.is_paid = True
        order.order_status = 'CONFIRMED'
        order.save()

        # Mark all pending items for customer as ordered
        user_cart = Cart.objects.filter(cart_id=order.customer).first()
        if user_cart:
            CartItem.objects.filter(cart_object=user_cart, is_ordered=False).update(is_ordered=True)

        # If AJAX/fetch request, return redirect URL to home
        return JsonResponse({'status': 'success', 'redirect_url': reverse('home')})


def cart_count_context(request):
    context = {
        'nav_cart_count': 0,
        'nav_wishlist_count': 0,
        'user_wishlist_ids': set(),
    }
    if request.user.is_authenticated:
        try:
            cart = Cart.objects.filter(cart_id=request.user).first()
            if cart:
                context['nav_cart_count'] = CartItem.objects.filter(cart_object=cart, is_ordered=False).count()
        except Exception:
            pass

        try:
            wishlist = Wishlist.objects.filter(user=request.user).first()
            if wishlist:
                ids = WishlistItem.objects.filter(user_wishlist=wishlist).values_list('product_wishlist_id', flat=True)
                context['user_wishlist_ids'] = set(ids)
                context['nav_wishlist_count'] = len(context['user_wishlist_ids'])
        except Exception:
            pass

    return context


# ==========================================
# ORDER LIFECYCLE & DELIVERY TRANSITIONS
# ==========================================

VALID_TRANSITIONS = {
    'PLACED': ['CONFIRMED', 'PROCESSING', 'CANCELLED'],
    'CONFIRMED': ['PROCESSING', 'CANCELLED'],
    'PROCESSING': ['SHIPPED', 'CANCELLED'],
    'SHIPPED': ['IN_TRANSIT', 'OUT_FOR_DELIVERY', 'DELIVERED'],
    'IN_TRANSIT': ['OUT_FOR_DELIVERY', 'DELIVERED'],
    'OUT_FOR_DELIVERY': ['DELIVERED'],
    'DELIVERED': [],
    'CANCELLED': [],
}

def admin_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(f"{reverse('admin_login')}?next={request.path}")
        if not (request.user.is_staff or request.user.is_superuser):
            messages.error(request, "Access denied. Administrator privileges required.")
            return redirect('admin_login')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

class AdminLoginView(View):
    def get(self, request):
        if request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser):
            return redirect('admin_dashboard')
        return render(request, "admin_login.html")

    def post(self, request):
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            if user.is_staff or user.is_superuser:
                login(request, user)
                next_url = request.POST.get('next') or request.GET.get('next') or reverse('admin_dashboard')
                return redirect(next_url)
            else:
                return render(request, "admin_login.html", {
                    'error': "Access denied. Your account does not have administrator privileges.",
                    'username': username
                })
        return render(request, "admin_login.html", {
            'error': "Invalid administrator credentials. Please check your username and password.",
            'username': username
        })

class AdminLogoutView(View):
    def get(self, request):
        logout(request)
        return redirect('admin_login')

    def post(self, request):
        logout(request)
        return redirect('admin_login')

class AdminDashboardView(View):
    def get(self, request):
        if not request.user.is_authenticated:
            return redirect(f"{reverse('admin_login')}?next={request.path}")
        if not (request.user.is_staff or request.user.is_superuser):
            return HttpResponseForbidden("Access Denied: Administrator privileges required.")

        all_orders = OrederModel.objects.all()
        total_orders = all_orders.count()
        pending_orders = all_orders.filter(order_status='PLACED').count()
        confirmed_orders = all_orders.filter(order_status='CONFIRMED').count()
        processing_orders = all_orders.filter(order_status='PROCESSING').count()
        shipped_orders = all_orders.filter(order_status__in=['SHIPPED', 'IN_TRANSIT', 'OUT_FOR_DELIVERY']).count()
        delivered_orders = all_orders.filter(order_status='DELIVERED').count()
        cancelled_orders = all_orders.filter(order_status='CANCELLED').count()

        # Revenue: only successfully paid orders
        paid_orders = all_orders.filter(is_paid=True)
        paid_items = OrderItem.objects.filter(order_object__in=paid_orders)
        items_revenue = sum(float(i.price) for i in paid_items)
        shipping_revenue = paid_orders.filter(orderitem__isnull=False).distinct().count() * 10.0
        total_revenue = items_revenue + shipping_revenue

        total_products = ProductModel.objects.count()

        orders_qs = all_orders.select_related('customer').prefetch_related('orderitem_set', 'orderitem_set__product_object').order_by('-id')

        q = request.GET.get('q', '').strip()
        if q:
            orders_qs = orders_qs.filter(
                Q(id__icontains=q) |
                Q(customer__username__icontains=q) |
                Q(customer__email__icontains=q) |
                Q(phoneNumber__icontains=q) |
                Q(tracking_number__icontains=q)
            )

        status_filter = request.GET.get('status', '').strip()
        if status_filter:
            orders_qs = orders_qs.filter(order_status=status_filter)

        payment_filter = request.GET.get('payment', '').strip()
        if payment_filter == 'paid':
            orders_qs = orders_qs.filter(is_paid=True)
        elif payment_filter == 'unpaid':
            orders_qs = orders_qs.filter(is_paid=False)

        paginator = Paginator(orders_qs, 12)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        context = {
            'total_orders': total_orders,
            'pending_orders': pending_orders,
            'confirmed_orders': confirmed_orders,
            'processing_orders': processing_orders,
            'shipped_orders': shipped_orders,
            'delivered_orders': delivered_orders,
            'cancelled_orders': cancelled_orders,
            'total_revenue': total_revenue,
            'total_products': total_products,
            'page_obj': page_obj,
            'q': q,
            'status_filter': status_filter,
            'payment_filter': payment_filter,
            'status_choices': OrederModel.STATUS_CHOICES,
        }
        return render(request, "admin_dashboard.html", context)

class AdminOrderDetailView(View):
    def get(self, request, pk):
        if not request.user.is_authenticated:
            return redirect(f"{reverse('admin_login')}?next={request.path}")
        if not (request.user.is_staff or request.user.is_superuser):
            return HttpResponseForbidden("Access Denied: Administrator privileges required.")

        order = get_object_or_404(OrederModel, id=pk)
        items = OrderItem.objects.filter(order_object=order).select_related('product_object', 'size_object')
        subtotal = sum(float(i.price) for i in items)
        shipping_fee = 10.0 if items else 0.0
        grand_total = subtotal + shipping_fee

        allowed_next_statuses = VALID_TRANSITIONS.get(order.order_status, [])
        status_display_map = dict(OrederModel.STATUS_CHOICES)
        allowed_options = [(code, status_display_map.get(code, code)) for code in allowed_next_statuses]

        context = {
            'order': order,
            'items': items,
            'subtotal': subtotal,
            'shipping_fee': shipping_fee,
            'grand_total': grand_total,
            'allowed_options': allowed_options,
        }
        return render(request, "admin_order_detail.html", context)

class AdminOrderStatusUpdateView(View):
    def post(self, request, pk):
        if not request.user.is_authenticated or not (request.user.is_staff or request.user.is_superuser):
            return JsonResponse({'status': 'error', 'message': 'Unauthorized'}, status=403)

        order = get_object_or_404(OrederModel, id=pk)
        new_status = request.POST.get('new_status', '').strip()
        courier_name = (request.POST.get('courier_name') or request.POST.get('carrier_name') or '').strip()
        tracking_number = request.POST.get('tracking_number', '').strip()

        allowed_next = VALID_TRANSITIONS.get(order.order_status, [])
        if new_status not in allowed_next:
            messages.error(request, f"Invalid transition from {order.get_order_status_display()} to {new_status}.")
            return redirect('admin_order_detail', pk=order.id)

        order.order_status = new_status

        if courier_name:
            order.courier_name = courier_name
        if tracking_number:
            order.tracking_number = tracking_number

        if new_status in ['SHIPPED', 'IN_TRANSIT'] and not order.shipped_at:
            order.shipped_at = timezone.now()

        if new_status == 'DELIVERED':
            order.delivered_at = timezone.now()
            # If COD, payment is fulfilled upon delivery
            if order.payment_option == 'COD':
                order.is_paid = True

        order.save()
        messages.success(request, f"Order #{order.id} status updated to {order.get_order_status_display()}.")
        return redirect('admin_order_detail', pk=order.id)

class CustomerOrderDetailView(View):
    def get(self, request, pk):
        if not request.user.is_authenticated:
            return redirect(f"{reverse('login')}?next={request.path}")

        # Secure isolation: Customer can only view their own orders
        order = get_object_or_404(OrederModel, id=pk, customer=request.user)
        items = OrderItem.objects.filter(order_object=order).select_related('product_object', 'size_object')
        subtotal = sum(float(i.price) for i in items)
        shipping_fee = 10.0 if items else 0.0
        grand_total = subtotal + shipping_fee

        context = {
            'order': order,
            'items': items,
            'subtotal': subtotal,
            'shipping_fee': shipping_fee,
            'grand_total': grand_total,
        }
        return render(request, "order_tracking.html", context)
