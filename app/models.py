from django.db import models
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django import forms
# Create your models here.
class CreateUserForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']
class Product(models.Model):
    name = models.CharField(max_length=200, null=True)
    price = models.IntegerField()
    digital = models.BooleanField(default=False, null=True, blank=False)
    image = models.ImageField(null=True, blank=True)
    category = models.ManyToManyField('Category', related_name='product', blank=True)
    detail = models.TextField(null=True)

    @property
    def imageURL(self):
        try:
            url = self.image.url
        except:
            url = ''
        return url
    
    def __str__(self):
        return self.name
class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Chờ xác nhận'),
        ('processing', 'Đang xử lý'),
        ('shipping', 'Đang giao hàng'),
        ('delivered', 'Đã giao hàng'),
        ('cancelled', 'Đã hủy'),
    ]
    customer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    date_ordered = models.DateTimeField(auto_now_add=True)
    complete = models.BooleanField(default=False, null=True, blank=False)
    transaction_id = models.CharField(max_length=200, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    def __str__(self):
        return str(self.id)
    @property
    def get_cart_items(self):
        orderitems = self.orderitem_set.all()
        total = sum([item.quantity for item in orderitems])
        return total
    @property
    def get_cart_total(self):
        orderitems = self.orderitem_set.all()
        total = sum([item.get_total for item in orderitems])
        return total
class OrderItem(models.Model):
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True)
    quantity = models.IntegerField(default=0, null=True, blank=True)
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return str(self.product)
    @property
    def get_total(self):
        total = self.product.price * self.quantity
        return total
class ShippingAddress(models.Model):
    customer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True)
    address = models.CharField(max_length=200, null=True)
    mobile = models.CharField(max_length=200, null=True)
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.address
class Category(models.Model):
    sub_category = models.ForeignKey( 'self', on_delete=models.CASCADE, related_name='sub_categories', null=True, blank=True)
    is_sub = models.BooleanField(default=False)
    name = models.CharField(max_length=200, null=True)
    slug = models.SlugField(max_length=200, unique=True)
    def __str__(self):
        return self.name
class ShippingForm(forms.ModelForm):
    name = forms.CharField(
        max_length=200,
        label="Họ và tên",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nhập họ tên...'
        })
    )
    mobile = forms.CharField(
        max_length=20,
        label="Số điện thoại", 
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nhập SĐT...'
        })
    )
    email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={
            'class': 'form-control', 
            'placeholder': 'Nhập email...'
        })
    )
    address = forms.CharField(
        max_length=200,
        label="Địa chỉ",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nhập địa chỉ...'
        })
    )

    class Meta:
        model = ShippingAddress
        fields = ['address', 'mobile', 'email']  # Chỉ để các field thực sự cần

    def clean_mobile(self):
        """Validate số điện thoại"""
        mobile = self.cleaned_data.get('mobile')
        if mobile and not mobile.replace(' ', '').replace('-', '').isdigit():
            raise forms.ValidationError("Số điện thoại chỉ được chứa chữ số")
        return mobile