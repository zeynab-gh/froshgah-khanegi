from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Product, Cart, CartItem
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST


 

@csrf_exempt
@require_POST
def add_to_cart(request, product_id):
    try:
        # بررسی اینکه کاربر لاگین هست یا نه
        if not request.user.is_authenticated:
            # اگر درخواست AJAX هست
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'message': 'لطفاً ابتدا وارد حساب کاربری خود شوید',
                    'login_required': True
                }, status=401)
            # اگر درخواست معمولی هست
            messages.error(request, 'لطفاً ابتدا وارد حساب کاربری خود شوید')
            return redirect('login')  # به صفحه لاگین ریدایرکت کن
        
        product = get_object_or_404(Product, id=product_id)
        quantity = int(request.POST.get('quantity', 1))
        
        # دریافت یا ایجاد سبد خرید
        cart, created = Cart.objects.get_or_create(user=request.user, completed=False)
        
        # بررسی وجود محصول در سبد خرید
        cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
        
        if not created:
            cart_item.quantity += quantity
        else:
            cart_item.quantity = quantity
            
        cart_item.save()
        
        # محاسبه تعداد کل آیتم‌های سبد خرید
        cart_items_count = CartItem.objects.filter(cart=cart).count()
        
        # اگر درخواست AJAX هست
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': f'{product.name} به سبد خرید اضافه شد',
                'cart_item_count': cart_items_count,
                'product_name': product.name
            })
        
        # اگر درخواست معمولی هست
        messages.success(request, f'{product.name} به سبد خرید اضافه شد')
        return redirect('cart_summary')
    
    except Exception as e:
        # اگر درخواست AJAX هست
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'message': f'خطا در افزودن به سبد خرید: {str(e)}'
            }, status=500)
        
        # اگر درخواست معمولی هست
        messages.error(request, 'خطا در افزودن به سبد خرید')
        return redirect('cart:cart_summary')
    


@login_required(login_url='/accounts/login/')
def cart_summary(request):
    try:
        cart = Cart.objects.get(user=request.user, completed=False)
        cart_items = CartItem.objects.filter(cart=cart)
        cart_total = sum(item.get_cost() for item in cart_items)
    except Cart.DoesNotExist:
        cart_items = []
        cart_total = 0
    
    context = {
        'cart_items': cart_items,
        'cart_total': cart_total,
    }
    return render(request, 'cart_summary.html', context)


def update_cart(request, item_id):
    if request.method == 'POST':
        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        quantity = int(request.POST.get('quantity', 1))
        
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
            messages.success(request, 'تعداد محصول به‌روزرسانی شد')
        else:
            cart_item.delete()
            messages.success(request, 'محصول از سبد خرید حذف شد')
        
        return redirect('cart_summary')
    
    return redirect('cart_summary')

def remove_from_cart(request, item_id):
    if request.method == 'POST':
        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        cart_item.delete()
        messages.success(request, 'محصول از سبد خرید حذف شد')
    
    return redirect('cart_summary')
