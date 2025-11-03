from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.conf import settings
from shop.models import Product
from .models import Order, OrderItem, ShippingAddress
from cart.models import Cart, CartItem
from django.views.decorators.http import require_POST
import random


@login_required
def payment_success(request, order_id=None):
    if order_id:
        # حالت با order_id مشخص
        order = get_object_or_404(Order, id=order_id, user=request.user)
        order.is_paid = True
        order.payment_date = timezone.now()
        order.status = 'paid'
        order.save()
        
        return render(request, 'payment/payment_success.html', {'order': order})
    else:
        # حالت بدون order_id - آخرین سفارش کاربر را نشان می‌دهد
        try:
            order = Order.objects.filter(user=request.user, is_paid=True).latest('created_at')
            return render(request, 'payment/payment_success.html', {'order': order})
        except Order.DoesNotExist:
            # اگر سفارشی پیدا نشد
            return render(request, 'payment/payment_success.html', {'order': None})
        





@login_required
def checkout(request):
    """صفحه پرداخت و تکمیل سفارش"""
    try:
        # دریافت سبد خرید کاربر
        cart = Cart.objects.get(user=request.user, completed=False)
        cart_items = CartItem.objects.filter(cart=cart)
        
        # اگر سبد خرید خالی است، بازگشت به صفحه سبد خرید
        if not cart_items.exists():
            messages.warning(request, 'سبد خرید شما خالی است.')
            return redirect('cart_summary')
        
        # محاسبه جمع کل
        total_amount = sum(item.product.price * item.quantity for item in cart_items)
        
        # دریافت آدرس‌های کاربر
        addresses = ShippingAddress.objects.filter(user=request.user)
        
        context = {
            'cart_items': cart_items,
            'total_amount': total_amount,
            'addresses': addresses,
        }
        
        return render(request, 'payment/checkout.html', context)
    
    except Cart.DoesNotExist:
        messages.warning(request, 'سبد خرید شما خالی است.')
        return redirect('cart:cart_summary')


@csrf_exempt
@login_required
def create_order(request):
    """ایجاد سفارش جدید"""
    if request.method == 'POST':
        try:
            # دریافت سبد خرید کاربر
            cart = Cart.objects.get(user=request.user, completed=False)
            cart_items = CartItem.objects.filter(cart=cart)
            
            if not cart_items.exists():
                return JsonResponse({
                    'success': False,
                    'message': 'سبد خرید شما خالی است.'
                })
            
            # دریافت آدرس
            address_id = request.POST.get('address_id')
            shipping_address = None
            
            if address_id and address_id != 'null' and address_id != 'undefined':
                shipping_address = ShippingAddress.objects.get(id=address_id, user=request.user)
            else:
                # ایجاد آدرس جدید
                shipping_address = ShippingAddress.objects.create(
                    user=request.user,
                    full_name=request.POST.get('full_name'),
                    email=request.POST.get('email'),
                    phone=request.POST.get('phone'),
                    address1=request.POST.get('address1'),
                    address2=request.POST.get('address2', ''),
                    city=request.POST.get('city'),
                    state=request.POST.get('state'),
                    zipcode=request.POST.get('zipcode'),
                    country=request.POST.get('country', 'ایران')
                )
            
            # محاسبه جمع کل
            total_amount = sum(item.product.price * item.quantity for item in cart_items)
            
            # ایجاد سفارش
            order = Order.objects.create(
                user=request.user,
                shipping_address=shipping_address,
                total_amount=total_amount,
                payment_method=request.POST.get('payment_method', 'online')
            )
            
            # ایجاد آیتم‌های سفارش
            for cart_item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    price=cart_item.product.price,
                    quantity=cart_item.quantity
                )
            
            # علامت گذاری سبد خرید به عنوان تکمیل شده
            cart.completed = True
            cart.save()
            
            return JsonResponse({
                'success': True,
                'order_id': order.id,
                'message': 'سفارش با موفقیت ایجاد شد.'
            })
            
        except Cart.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'سبد خرید شما خالی است.'
            })
        except ShippingAddress.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'آدرس انتخاب شده معتبر نیست.'
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'خطا در ایجاد سفارش: {str(e)}'
            })
    
    return JsonResponse({
        'success': False,
        'message': 'درخواست نامعتبر'
    })



@login_required
def order_confirm(request, order_id):
    """صفحه تایید نهایی سفارش"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    context = {
        'order': order,
    }
    
    return render(request, 'payment/order_confirm.html', context)

    


@csrf_exempt
@login_required
def save_address(request):
    """ذخیره آدرس جدید"""
    if request.method == 'POST':
        try:
            # ایجاد آدرس جدید
            shipping_address = ShippingAddress.objects.create(
                user=request.user,
                full_name=request.POST.get('full_name'),
                email=request.POST.get('email'),
                phone=request.POST.get('phone'),
                address1=request.POST.get('address1'),
                address2=request.POST.get('address2', ''),
                city=request.POST.get('city'),
                state=request.POST.get('state'),
                zipcode=request.POST.get('zipcode'),
                country=request.POST.get('country', 'ایران')
            )
            
            return JsonResponse({
                'success': True,
                'address_id': shipping_address.id,  # این خط باید address_id برگرداند
                'message': 'آدرس با موفقیت ذخیره شد.'
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'خطا در ذخیره آدرس: {str(e)}'
            })
    
    return JsonResponse({
        'success': False,
        'message': 'درخواست نامعتبر'
    })





@login_required
def process_payment(request, order_id):
    """صفحه پرداخت آنلاین"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    # در اینجا می‌توانید به درگاه پرداخت متصل شوید
    # این یک نمونه ساده است
    
    context = {
        'order': order,
    }
    
    return render(request, 'payment/process_payment.html', context)





@login_required
def process_payment(request, order_id):
    """صفحه پرداخت آنلاین"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    context = {
        'order': order,
    }
    
    return render(request, 'payment/process_payment.html', context)

@login_required
def simulated_gateway(request, order_id):
    """درگاه پرداخت شبیه‌سازی شده"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    # تولید یک شماره پیگیری شبیه‌سازی شده
    ref_id = f"REF{random.randint(10000000, 99999999)}"
    
    context = {
        'order': order,
        'ref_id': ref_id,
    }
    
    return render(request, 'payment/simulated_gateway.html', context)

@login_required
def process_simulated_payment(request, order_id):
    """پردازش پرداخت شبیه‌سازی شده"""
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id, user=request.user)
        
        # دریافت اطلاعات از فرم
        card_number = request.POST.get('card_number', '')
        expiry_date = request.POST.get('expiry_date', '')
        cvv2 = request.POST.get('cvv2', '')
        password = request.POST.get('password', '')
        
        # شبیه‌سازی پرداخت (80% موفقیت، 20% شکست)
        is_successful = random.random() > 0.2
        
        if is_successful:
            # پرداخت موفق
            order.is_paid = True
            order.status = 'paid'
            order.payment_date = timezone.now()
            order.save()
            
            return redirect('payment:payment_success', order_id=order.id)
        else:
            # پرداخت ناموفق
            return redirect('payment:payment_failed', order_id=order.id)
    
    return redirect('payment:simulated_gateway', order_id=order_id)

@login_required
def payment_failed(request, order_id):
    """صفحه پرداخت ناموفق"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    context = {
        'order': order,
    }
    
    return render(request, 'payment/payment_failed.html', context)