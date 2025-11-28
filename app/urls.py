from django.contrib import admin
from django.urls import path
from . import views 
urlpatterns = [
    path('', views.get_base, name='base' ),
    path('cart/', views.cart, name='cart' ),
    path('checkout/', views.checkout, name='checkout' ),
    path('update_item/', views.updateItem, name='update_item' ),
    path('register/', views.register, name='register' ),
    path('login/', views.loginPage, name='login' ),
    path('logout/', views.logoutPage, name='logout' ),
    path('search/', views.search, name='search' ),
    path('category/', views.category, name='category' ),
    path('invoice/<int:order_id>/', views.invoice, name='invoice'),
    path('order-history/', views.order_history, name='order_history'),
    path('cancel-order/<int:order_id>/', views.cancel_order, name='cancel_order'),
    path('admin-orders/', views.admin_orders, name='admin_orders'),
    path('detail/', views.detail, name='detail' ),
    path('shop/', views.shop, name='shop' ),
]