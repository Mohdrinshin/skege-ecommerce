from django.db import models
from user_app.models import*


class BaseModel(models.Model):

    created_date = models.DateField(auto_now_add=True)

    updated_date = models.DateField(auto_now=True)


class Category(BaseModel):

    category_name = models.CharField(max_length=100)

    def __str__(self):
        return self.category_name

class BrandModel(BaseModel):

    brand_name = models.CharField(max_length=100)

    brand_img = models.ImageField(upload_to="StaticImage",blank=True,null=True)

    def __str__(self):
        return self.brand_name

class SizeModel(models.Model):

    size = models.CharField(max_length=100)

    def __str__(self):
        return self.size

class TagModel(BaseModel):

    tage_name = models.CharField(max_length=100)

    def __str__(self):
        return self.tage_name

class ProductModel(BaseModel):

    title = models.CharField(max_length=100)

    product_img = models.ImageField(upload_to="StaticImage",blank=True,null=True)

    product_price = models.DecimalField(max_digits=8, decimal_places=2)

    product_description = models.TextField()

    colour = models.CharField(max_length=100)

    brand_object = models.ForeignKey(BrandModel,on_delete=models.CASCADE)

    category_object = models.ForeignKey(Category,on_delete=models.CASCADE)

    tag_object = models.ForeignKey(TagModel,on_delete=models.CASCADE)

    size_object = models.ManyToManyField(SizeModel)

    def __str__(self):
        return self.title
    
class Cart(BaseModel):

    cart_id = models.OneToOneField(CustomUserModel,on_delete=models.CASCADE)

class CartItem(BaseModel):

    cart_object = models.ForeignKey(Cart,on_delete=models.CASCADE)

    product_object = models.ForeignKey(ProductModel,on_delete=models.CASCADE)

    quantity = models.PositiveIntegerField()
    
    Size_object = models.ForeignKey(SizeModel,on_delete=models.CASCADE)

    is_ordered = models.BooleanField(default=False)

    @property # method ne models they oru object aakan use cheyyne decorater

    def ItemTotal(self):

        total = self.quantity * self.product_object.product_price

        return total
    

class OrederModel(BaseModel):

    STATUS_CHOICES = [
        ('PLACED', 'Order Placed'),
        ('CONFIRMED', 'Payment Confirmed'),
        ('PROCESSING', 'Processing'),
        ('SHIPPED', 'Shipped'),
        ('IN_TRANSIT', 'In Transit'),
        ('OUT_FOR_DELIVERY', 'Out for Delivery'),
        ('DELIVERED', 'Delivered'),
        ('CANCELLED', 'Cancelled'),
    ]

    customer  = models.ForeignKey(CustomUserModel,on_delete=models.CASCADE)

    address = models.TextField()

    phoneNumber = models.CharField(max_length=100)

    payment_method = [
        ('COD','COD'),
        ('ONLINE','ONLINE')
    ]

    payment_option = models.CharField(max_length=100,choices=payment_method)

    order_id = models.CharField(max_length=100, null=True, blank=True)

    is_paid = models.BooleanField(default=False)

    order_status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='PLACED')

    tracking_number = models.CharField(max_length=100, null=True, blank=True)

    courier_name = models.CharField(max_length=100, null=True, blank=True)

    shipped_at = models.DateTimeField(null=True, blank=True)

    delivered_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Order #{self.id} - {self.customer.username} ({self.order_status})"

    @property
    def total_amount(self):
        items = self.orderitem_set.all()
        subtotal = sum(float(i.price) for i in items)
        return subtotal + 10.0 if items else 0.0

    @property
    def status_badge_class(self):
        classes = {
            'PLACED': 'bg-blue-50 text-blue-700 border-blue-200',
            'CONFIRMED': 'bg-indigo-50 text-indigo-700 border-indigo-200',
            'PROCESSING': 'bg-amber-50 text-amber-700 border-amber-200',
            'SHIPPED': 'bg-purple-50 text-purple-700 border-purple-200',
            'IN_TRANSIT': 'bg-cyan-50 text-cyan-700 border-cyan-200',
            'OUT_FOR_DELIVERY': 'bg-orange-50 text-orange-700 border-orange-200',
            'DELIVERED': 'bg-emerald-50 text-emerald-700 border-emerald-200',
            'CANCELLED': 'bg-red-50 text-red-600 border-red-200',
        }
        return classes.get(self.order_status, 'bg-gray-50 text-gray-700 border-gray-200')

class OrderItem(BaseModel):

    order_object = models.ForeignKey(OrederModel,on_delete=models.CASCADE)

    product_object = models.ForeignKey(ProductModel,on_delete=models.CASCADE)

    size_object = models.ForeignKey(SizeModel,on_delete=models.CASCADE)

    quantity = models.PositiveIntegerField()

    price = models.CharField(max_length=100)

    @property # method ne models they oru object aakan use cheyyne decorater

    def ItemTotal(self):

        total = self.quantity * self.product_object.product_price

        return total


class Wishlist(BaseModel):

    user = models.OneToOneField(CustomUserModel,on_delete=models.CASCADE)

    # def __str__(self):
    #     return self.user.username

class WishlistItem(BaseModel):

    user_wishlist = models.ForeignKey(Wishlist,on_delete=models.CASCADE)

    product_wishlist = models.ForeignKey(ProductModel,on_delete=models.CASCADE)