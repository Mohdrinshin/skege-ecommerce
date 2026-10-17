from django.contrib import admin
from product_app.models import *

admin.site.register(BrandModel)

admin.site.register(TagModel)

admin.site.register(SizeModel)

admin.site.register(ProductModel)

admin.site.register(Category)

admin.site.register(Cart)

admin.site.register(CartItem)

class OrederModelAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer', 'order_status', 'payment_option', 'is_paid', 'created_date', 'delivered_at']
    list_filter = ['order_status', 'payment_option', 'is_paid', 'created_date']
    search_fields = ['id', 'customer__username', 'customer__email', 'tracking_number', 'phoneNumber']

admin.site.register(OrederModel, OrederModelAdmin)

admin.site.register(OrderItem)

admin.site.register(Wishlist)

admin.site.register(WishlistItem)


