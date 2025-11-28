from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from .models import *
import json
import datetime
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
# Create your views here.
def get_base(request):
    if request.user.is_authenticated:
        customer = request.user
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        items = order.orderitem_set.all()
        cartItems = order.get_cart_items
    else:   
        items = []
        order = {'get_cart_total':0, 'get_cart_items':0}
        cartItems = 0
    category = Category.objects.filter(is_sub=False)
    active_category = request.GET.get('category','')
    # Tất cả sản phẩm nổi bật (hoặc lấy 8 cái mới nhất)
    featured_products = Product.objects.all()[:8]

    # Sản phẩm Bandai
    bandai_products = Product.objects.filter(category__slug='bandai')[:8]
    context = {
        "featured_products": featured_products,
        "bandai_products": bandai_products,
        "cartItems": cartItems,
        'category': category,
        'active_category': active_category
    }    
    return render(request, 'app/home.html', context)
def cart(request):
    if request.user.is_authenticated:
        customer = request.user
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        items = order.orderitem_set.all()
        cartItems = order.get_cart_items
    else:   
        items = []
        order = {'get_cart_total':0, 'get_cart_items':0}
        cartItems = 0
    category = Category.objects.filter(is_sub=False)
    active_category = request.GET.get('category','')
    context={'items':items, 'order':order, "cartItems":cartItems, 'category': category, 'active_category': active_category}
    return render(request, 'app/cart.html', context)
def checkout(request):
    if request.user.is_authenticated:
        customer = request.user
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        items = order.orderitem_set.all()
        cartItems = order.get_cart_items
        
        # KIỂM TRA GIỎ HÀNG TRỐNG
        if order.get_cart_items == 0:
            messages.error(request, 'Giỏ hàng của bạn đang trống. Vui lòng thêm sản phẩm trước khi thanh toán.')
            return redirect('cart')
        
        if request.method == 'POST':
            form = ShippingForm(request.POST)
            if form.is_valid():
                # Xử lý đơn hàng
                try:
                    # Tạo transaction_id
                    transaction_id = datetime.datetime.now().timestamp()
                    order.transaction_id = transaction_id
                    
                    # Cập nhật thông tin user
                    shipping_data = form.cleaned_data
                    customer.first_name = shipping_data['name']
                    customer.email = shipping_data['email']
                    customer.save()
                    
                    # QUAN TRỌNG: Đánh dấu đơn hàng hoàn thành
                    order.complete = True
                    if hasattr(order, 'status'):
                        order.status = 'pending'  # Nếu có field status
                    order.save()
                    
                    # Lưu thông tin giao hàng
                    shipping = form.save(commit=False)
                    shipping.customer = customer
                    shipping.order = order
                    shipping.save()
                    
                    # Chuyển đến trang hóa đơn
                    return redirect('invoice', order_id=order.id)
                    
                except Exception as e:
                    messages.error(request, f'Có lỗi xảy ra khi xử lý đơn hàng: {str(e)}')
            else:
                messages.error(request, 'Vui lòng kiểm tra lại thông tin giao hàng.')
        else:
            # Pre-fill form với thông tin user nếu có
            initial_data = {
                'name': customer.get_full_name() or customer.username,
                'email': customer.email,
            }
            form = ShippingForm(initial=initial_data)
    else:
        messages.error(request, 'Vui lòng đăng nhập để thanh toán.')
        return redirect('login')
    
    category = Category.objects.filter(is_sub=False)
    active_category = request.GET.get('category','')
    
    context = {
        'items': items, 
        'order': order, 
        'cartItems': cartItems, 
        'category': category, 
        'active_category': active_category,
        'form': form
    }
    return render(request, 'app/checkout.html', context)
def register(request):
    form = CreateUserForm()
    if request.method == 'POST':
        form = CreateUserForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
        else:
            print("Lỗi đăng ký:", form.errors)
    category = Category.objects.filter(is_sub=False)
    active_category = request.GET.get('category','')
    context = {"form": form, 'category': category, 'active_category': active_category}
    return render(request, 'app/register.html', context)
def loginPage(request):
    if request.user.is_authenticated:
        return redirect('base')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('base')
        else:
            messages.info(request, 'Tên đăng nhập hoặc mật khẩu không đúng')
    category = Category.objects.filter(is_sub=False)
    active_category = request.GET.get('category','')
    context = {'category': category, 'active_category': active_category}
    return render(request, 'app/login.html', context)
def logoutPage(request):
    logout(request)
    return redirect('login')
def search(request):
    if request.user.is_authenticated:
        customer = request.user
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        items = order.orderitem_set.all()
        cartItems = order.get_cart_items
    else:   
        items = []
        order = {'get_cart_total':0, 'get_cart_items':0}
        cartItems = 0
    if request.method == "POST":
        searchID = request.POST.get('searchID', '').strip()
        if searchID == "":
            keys = []
        else:
            keys = Product.objects.filter(name__icontains=searchID)
    category = Category.objects.filter(is_sub=False)
    active_category = request.GET.get('category','')
    return render(request, 'app/search.html', {"searchID": searchID, "keys": keys, "cartItems":cartItems, 'category': category, 'active_category': active_category})
def category(request):
    if request.user.is_authenticated:
        customer = request.user
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        items = order.orderitem_set.all()
        cartItems = order.get_cart_items
    else:   
        items = []
        order = {'get_cart_total':0, 'get_cart_items':0}
        cartItems = 0
    category = Category.objects.filter(is_sub=False)
    active_category = request.GET.get('category','')
    if active_category:
        products = Product.objects.filter(category__slug=active_category)
    context = {'category': category, 'products': products, 'active_category': active_category, "cartItems":cartItems}
    return render(request, 'app/category.html', context)
@login_required
def updateItem(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    try:
        data = json.loads(request.body)
        productId = data['productId']
        action = data['action']
        print("Data nhận được:", data)
    except Exception as e:
        print("Lỗi JSON:", e)
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    try:
        # KIỂM TRA CUSTOMER
        customer = request.user 
        print("Customer tìm thấy:", customer)
    except AttributeError as e:
        print("LỖI: User chưa có Customer!")
        return JsonResponse({'error': 'Customer profile not found. Please contact admin.'}, status=500)
    except Exception as e:
        print("Lỗi khác khi lấy Customer:", e)
        return JsonResponse({'error': str(e)}, status=500)

    try:
        product = Product.objects.get(id=productId)
    except Product.DoesNotExist:
        return JsonResponse({'error': 'Product not found'}, status=404)

    order, created = Order.objects.get_or_create(customer=customer, complete=False)
    orderItem, created = OrderItem.objects.get_or_create(order=order, product=product)

    if action == 'add':
        orderItem.quantity += 1
    elif action == 'remove':
        orderItem.quantity -= 1

    orderItem.save()

    if orderItem.quantity <= 0:
        orderItem.delete()

    print("Cập nhật thành công! Số lượng:", order.get_cart_items)
    return JsonResponse({
        'status': 'success',
        'message': 'Cập nhật giỏ hàng thành công',
        'cart_items': order.get_cart_items,
        'cart_total': str(order.get_cart_total)
    })
@login_required
def invoice(request, order_id):
    """Hiển thị hóa đơn"""
    order = get_object_or_404(Order, id=order_id, customer=request.user)
    items = order.orderitem_set.all()
    
    # Lấy thông tin giao hàng
    try:
        shipping = ShippingAddress.objects.get(order=order)
    except ShippingAddress.DoesNotExist:
        shipping = None
    
    category = Category.objects.filter(is_sub=False)
    
    context = {
        'order': order,
        'items': items,
        'shipping': shipping,
        'category': category
    }
    
    return render(request, 'app/invoice.html', context)
@login_required
def order_history(request):
    """Hiển thị lịch sử đơn hàng – chỉ hiện những đơn đã có sản phẩm hoặc đã hoàn thành thanh toán"""
    orders = Order.objects.filter(
        customer=request.user,
        complete=True  # CHỈ lấy đơn hàng đã hoàn thành thanh toán
    ).order_by('-date_ordered')
    
    # Phần giỏ hàng hiện tại (không ảnh hưởng)
    try:
        current_order = Order.objects.filter(customer=request.user, complete=False).first()
        cartItems = current_order.get_cart_items if current_order else 0
    except:
        cartItems = 0

    category = Category.objects.filter(is_sub=False)
    active_category = request.GET.get('category', '')

    context = {
        'orders': orders,
        'cartItems': cartItems,
        'category': category,
        'active_category': active_category
    }
    return render(request, 'app/order_history.html', context)
@login_required
def cancel_order(request, order_id):
    """Hủy đơn hàng bằng cách đổi trạng thái"""
    order = get_object_or_404(Order, id=order_id, customer=request.user)
    
    if request.method == 'POST':
        # KIỂM TRA ĐIỀU KIỆN CÓ THỂ HỦY
        # Cho phép hủy nếu đơn hàng chưa hoàn thành HOẶC đang ở trạng thái có thể hủy
        can_cancel = (not order.complete) or (order.status in ['pending', 'processing'])
        
        if can_cancel and order.status != 'cancelled':
            order.status = 'cancelled'
            order.save()
            messages.success(request, f'Đơn hàng #{order.id} đã được hủy thành công!')
        else:
            messages.error(request, 'Không thể hủy đơn hàng này.')
    
    return redirect('order_history')
@staff_member_required
def admin_orders(request):
    if request.user.is_authenticated:
        customer = request.user
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        items = order.orderitem_set.all()
        cartItems = order.get_cart_items
    else:   
        items = []
        order = {'get_cart_total':0, 'get_cart_items':0}
        cartItems = 0
    """Trang admin quản lý đơn hàng - Liệt kê và cập nhật trạng thái """
 
    orders = Order.objects.filter(
        customer=request.user,
        complete=True  # CHỈ lấy đơn hàng đã hoàn thành thanh toán
    ).order_by('-date_ordered')
    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        new_status = request.POST.get('status')
        
        if order_id and new_status:
            try:
                order = get_object_or_404(Order, id=order_id)
                if new_status in dict(Order.STATUS_CHOICES):
                    order.status = new_status
                    order.save()
                    messages.success(request, f'Cập nhật trạng thái đơn hàng #{order_id} thành công!')
                else:
                    messages.error(request, 'Trạng thái không hợp lệ.')
            except Exception as e:
                messages.error(request, f'Lỗi khi cập nhật: {str(e)}')
    category = Category.objects.filter(is_sub=False)
    active_category = request.GET.get('category', '')
    context = {
        'orders': orders,
        'cartItems': cartItems,
        'category': category,
        'active_category': active_category
    }
    return render(request, 'app/admin_orders.html', context)
def detail(request):
    if request.user.is_authenticated:
        customer = request.user
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        items = order.orderitem_set.all()
        cartItems = order.get_cart_items
    else:   
        items = []
        order = {'get_cart_total':0, 'get_cart_items':0}
        cartItems = 0
    id = request.GET.get('id')
    products = Product.objects.filter(id=id)
    category = Category.objects.filter(is_sub=False)
    active_category = request.GET.get('category','')
    context={"products":products, "cartItems":cartItems, 'category': category, 'active_category': active_category}
    return render(request, 'app/detail.html', context)
from .models import Product

def shop(request):
    if request.user.is_authenticated:
        customer = request.user
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        items = order.orderitem_set.all()
        cartItems = order.get_cart_items
    else:   
        items = []
        order = {'get_cart_total':0, 'get_cart_items':0}
        cartItems = 0
    category = Category.objects.filter(is_sub=False)
    active_category = request.GET.get('category','')

    sort = request.GET.get("sort", "")  # lấy sort từ URL
    products = Product.objects.all()

    # Lọc theo giá
    if sort == "low":
        products = products.order_by("price")
    elif sort == "high":
        products = products.order_by("-price")

    context = {
        "products": products,
        "sort": sort,
        "cartItems": cartItems,
        'category': category,
        'active_category': active_category
    }
    return render(request, "app/shop.html", context)
