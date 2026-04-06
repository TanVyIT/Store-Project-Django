from django.shortcuts import render
from django.http import JsonResponse
from .models import Product, Category, UserProfile, Order, OrderItem
from django.shortcuts import  get_object_or_404, redirect
from .models import Product, Category
from django.views.decorators.http import require_POST
from django.contrib import messages
from .vnpay import vnpay
from datetime import datetime
from django.conf import settings
from django.contrib.auth.decorators import login_required
from .forms import UserUpdateForm, ProfileUpdateForm

# home 
def home(request):
    # 1. Lấy toàn bộ sản phẩm và danh mục
    products = Product.objects.all()
    categories = Category.objects.all() 
    
    
    query = request.GET.get('q')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')

    # LỌC DANH MỤC MỚI THÊM NÈ
    category_id = request.GET.get('category')
    
    if category_id:
        # Nếu url có ?category=1 thì lọc sản phẩm thuộc category_id = 1
        products = products.filter(category_id=category_id)

    if query:
        products = products.filter(name__icontains=query)
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)
        
   
    cart = request.session.get('cart', {})
    cart_count = sum(cart.values()) 
    
    
    context = {
        'products': products,
        'categories': categories, 
        'cart_count': cart_count
    }
    return render(request, 'store/home.html', context)
# profile 
@login_required(login_url='/accounts/login/')
def profile(request):
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, instance=request.user.userprofile)
        
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, 'Hồ sơ của bạn đã được cập nhật thành công!')
            return redirect('profile') 
    else:
       
        profile, created = UserProfile.objects.get_or_create(user=request.user)
        
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=profile)

    context = {
        'u_form': u_form,
        'p_form': p_form
    }
    return render(request, 'store/profile.html', context)

# get api 
def get_products_api(request):
   
    products = Product.objects.all().values('id', 'name', 'price', 'image')
    
    
    products_list = list(products)
    
    return JsonResponse({
        'status': 'success',
        'count': len(products_list),
        'data': products_list
    }, safe=False)

# detail 
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    
    # Lấy giỏ hàng từ Session, tính tổng số lượng
    cart = request.session.get('cart', {})
    cart_count = sum(cart.values())
    
    # Truyền thêm cart_count ra HTML
    return render(request, 'store/product_detail.html', {'product': product, 'cart_count': cart_count})

def view_cart(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total_price = 0
    
    # Duyệt qua từng sản phẩm trong giỏ
    for product_id, quantity in cart.items():
        # Tìm sản phẩm trong Database
        product = Product.objects.filter(id=product_id).first()
        if product:
            item_total = product.price * quantity
            total_price += item_total
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'item_total': item_total
            })
            
    cart_count = sum(cart.values())
    
    context = {
        'cart_items': cart_items,
        'total_price': total_price,
        'cart_count': cart_count
    }
    return render(request, 'store/cart.html', context)

@require_POST
def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})
    pid = str(product_id) 

    
    quantity = int(request.POST.get('quantity', 1))
    action = request.POST.get('action', 'add') 

    # 2. Xử lý cộng vào giỏ
    if pid in cart:
        cart[pid] += quantity  
    else:
        cart[pid] = quantity   
        
    request.session['cart'] = cart
    
    if action == 'buy_now':
        return redirect('checkout') 
    else:
        return redirect('view_cart')


# 2. EVENT GIẢM SỐ LƯỢNG (-)
@require_POST
def decrease_cart(request, product_id):
    cart = request.session.get('cart', {})
    pid = str(product_id)

    if pid in cart:
        if cart[pid] > 1:
            cart[pid] -= 1 
        else:
            del cart[pid]  
            
        request.session['cart'] = cart

    return redirect('view_cart')


# 3. EVENT XÓA SẢN PHẨM KHỎI GIỎ
@require_POST
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    pid = str(product_id)

    if pid in cart:
        del cart[pid] 
        request.session['cart'] = cart

    return redirect('view_cart')

def checkout(request):
    cart = request.session.get('cart', {})
    
    if not cart:
        messages.error(request, "Giỏ hàng của bạn đang trống!")
        return redirect('view_cart')

    cart_items = []
    total_price = 0
    for product_id, quantity in cart.items():
        try:
            product = Product.objects.get(id=product_id)
            total_item_price = product.price * quantity
            total_price += total_item_price
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'total_item_price': total_item_price,
            })
        except Product.DoesNotExist:
            continue

    # XỬ LÝ SỰ KIỆN CLICK NÚT "XÁC NHẬN ĐẶT HÀNG"
    if request.method == 'POST':
        customer_name = request.POST.get('name')
        
        # --- TẠO URL THANH TOÁN VNPAY ---
        order_id = datetime.now().strftime('%Y%m%d%H%M%S') 
        amount = int(total_price) * 100 
        
        vnp = vnpay()
        vnp.requestData['vnp_Version'] = '2.1.0'
        vnp.requestData['vnp_Command'] = 'pay'
        vnp.requestData['vnp_TmnCode'] = settings.VNPAY_TMN_CODE
        vnp.requestData['vnp_Amount'] = str(amount)
        vnp.requestData['vnp_CurrCode'] = 'VND'
        vnp.requestData['vnp_TxnRef'] = order_id
        
        vnp.requestData['vnp_OrderInfo'] = f'ThanhToanDonHang_{order_id}'
        
        vnp.requestData['vnp_OrderType'] = 'billpayment'
        vnp.requestData['vnp_Locale'] = 'vn'
        vnp.requestData['vnp_ReturnUrl'] = settings.VNPAY_RETURN_URL
        
        ipaddr = request.META.get('REMOTE_ADDR')
        if ipaddr == '127.0.0.1':
            ipaddr = '113.160.92.202' 
        vnp.requestData['vnp_IpAddr'] = ipaddr
        
        vnp.requestData['vnp_CreateDate'] = datetime.now().strftime('%Y%m%d%H%M%S')

        request.session['temp_customer_name'] = customer_name

        # Lấy URL hoàn chỉnh và chuyển hướng khách sang trang VNPay
        vnpay_url = vnp.get_payment_url(settings.VNPAY_PAYMENT_URL, settings.VNPAY_HASH_SECRET)
        return redirect(vnpay_url)

    # PHẦN HIỂN THỊ GIAO DIỆN (GET)
    context = {
        'cart_items': cart_items,
        'total_price': total_price,
    }
    return render(request, 'store/checkout.html', context)

def payment_return(request):
    inputData = request.GET
    if inputData:
        vnp = vnpay()
        vnp.responseData = inputData.dict()
        order_id = inputData.get('vnp_TxnRef')
        vnp_ResponseCode = inputData.get('vnp_ResponseCode')
        vnp_Amount = inputData.get('vnp_Amount') # Lấy số tiền từ VNPay trả về

        if vnp.validate_response(settings.VNPAY_HASH_SECRET):
            if vnp_ResponseCode == "00":
                
                customer_name = request.session.get('temp_customer_name', 'Khách hàng')
                cart = request.session.get('cart', {})
                
                current_user = request.user if request.user.is_authenticated else None
                total_price_real = int(vnp_Amount) / 100 
                
                new_order = Order.objects.create(
                    user=current_user,
                    customer_name=customer_name,
                    is_paid=True, 
                    transaction_id=order_id,
                    total_price=total_price_real
                )
                
                # 3. Tạo các Chi tiết đơn hàng (OrderItem) từ Giỏ hàng
                for product_id, quantity in cart.items():
                    try:
                        product = Product.objects.get(id=product_id)
                        OrderItem.objects.create(
                            order=new_order,
                            product=product,
                            quantity=quantity
                        )
                    except Product.DoesNotExist:
                        continue 
                        
              
                request.session['cart'] = {}
                request.session.modified = True
                
                
                messages.success(request, f"Cảm ơn {customer_name}! Thanh toán thành công. Mã đơn của bạn là: {order_id}.")
                return redirect('home')
            else:
                messages.error(request, "Thanh toán bị hủy hoặc có lỗi xảy ra. Vui lòng thử lại.")
                return redirect('checkout')
        else:
            messages.error(request, "Lỗi bảo mật: Chữ ký không hợp lệ!")
            return redirect('home')

    return redirect('home')