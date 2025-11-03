from django.shortcuts import get_object_or_404, render, redirect
from .models import Product,Category
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from django import forms
from  . import views
from .forms import SingUpForm
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_protect
from django.contrib.auth import update_session_auth_hash
from django.shortcuts import render
from .forms import UserForm, ProfileForm
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q
from .models import Product, Category



@login_required
def update_info(request):
    return render(request, 'update_info.html')


def helloworld(request):
    all_products = Product.objects.all()
    return render(request, 'index.html',{'products': all_products})
 

def about(request):
    return render (request, 'about.html')

def contact(request):
    return render (request, 'contact.html')

def login_user(request):
    error = None
    
    if request.method == 'POST':
        # استفاده از get() برای جلوگیری از MultiValueDictKeyError
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        # بررسی وجود مقادیر
        if not username or not password:
            error = "لطفاً نام کاربری و رمز عبور را وارد کنید"
        else:
            # احراز هویت کاربر
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                # بررسی اگر کاربر می‌خواهد به خاطر سپرده شود
                remember_me = request.POST.get('remember')
                if not remember_me:
                    # تنظیم session برای منقضی شدن پس از بستن مرورگر
                    request.session.set_expiry(0)
                
                # هدایت به صفحه اصلی یا صفحه مورد نظر
                next_url = request.GET.get('next', 'home')
                messages.success(request, "با موفقیت وارد شدید")

                return redirect(next_url)
            else:
                error = "نام کاربری یا رمز عبور اشتباه است"
    
    return render(request, 'login.html', {'error': error})


def logout_user (request):
        logout(request)
        messages.success(request, "با موفقیت خارج شدید")
        return redirect("home")




def signup_user(request):
    if request.method == "POST":
        form = SingUpForm(request.POST)
        if form.is_valid():  # توجه: پرانتز اضافه شد
            user = form.save()
            
            # استفاده از password به جای password1 برای احراز هویت
            username = form.cleaned_data['username']
            password = form.cleaned_data['password1']  # یا از password2 هم می‌توانید استفاده کنید
            
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, "اکانت شما با موفقیت ساخته شد")
                return redirect("home")
            else:
                messages.error(request, "اطلاعات وارد شده را دوباره چک کنید.مشکلی پیش آمده است")
                return redirect("signup")
        else:
            messages.error(request, "لطفا اطلاعات را به درستی وارد کنید")
            # بهتر است فرم را دوباره نمایش دهیم تا کاربر خطاها را ببیند
            return render(request, 'signup.html', {'form': form})
    else:
        form = SingUpForm()
        return render(request, 'signup.html', {'form': form})
    



@login_required
@csrf_protect
@login_required
def update_user(request):
    if request.method == 'POST':
        user_form = UserForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, instance=request.user.profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'پروفایل شما با موفقیت به‌روزرسانی شد.')
            return redirect('update_info')
        else:
            messages.error(request, 'لطفاً خطاهای زیر را اصلاح کنید.')
    else:
        user_form = UserForm(instance=request.user)
        profile_form = ProfileForm(instance=request.user.profile)
    
    return render(request, 'update_user.html', {
        'user_form': user_form,
        'profile_form': profile_form
    })
 


 

def product(request, pk):
    product = get_object_or_404(Product.objects.prefetch_related('additional_images'), id=pk)
    return render(request, 'product.html', {'product': product})




def category(request,cat):
    cat = cat.replace("-"," ")
    try:
        category = Category.objects.get(name=cat)
        products = Product.objects.filter(category=category)
        return render(request, 'category.html',{'products': products, "category":category})
    except:
        messages.error(request, ('دسته بندی وجود ندارد'))
        return redirect("home")
    



@login_required(login_url='login')  # هدایت به صفحه اصلی اگر لاگین نکرده
def update_password(request):
    # اگر کاربر لاگین نکرده باشد، به صفحه اصلی هدایت می‌شود
    # و این تابع اجرا نمی‌شود
    
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # مهم: برای جلوگیری از خروج کاربر
            messages.success(request, 'رمز عبور شما با موفقیت تغییر یافت!')
            return redirect('home')
        else:
            messages.error(request, 'لطفاً خطاهای زیر را اصلاح کنید.')
    else:
        form = PasswordChangeForm(request.user)
    
    return render(request, 'update_password.html', {'form': form})




def product_search_view(request):
    # دریافت پارامترهای جستجو از URL
    query = request.GET.get('q', '')
    category = request.GET.get('category', '')
    min_price = request.GET.get('min_price', '')
    max_price = request.GET.get('max_price', '')
    brand = request.GET.get('brand', '')
    sort_by = request.GET.get('sort_by', '')
    tag = request.GET.get('tag', '')
    page = request.GET.get('page', 1)
    
    # شروع با همه محصولات
    products = Product.objects.all()
    
    # فیلتر بر اساس جستجوی متنی (در نام و توضیحات)
    if query:
        products = products.filter(
            Q(name__icontains=query) | 
            Q(description__icontains=query)
        )
    
    # فیلتر بر اساس دسته‌بندی
    if category:
        products = products.filter(category__name=category)
    
    # فیلتر بر اساس محدوده قیمت
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)
    
    
    if brand:
        products = products.filter(brand__name=brand)
    
   
    if tag:
        products = products.filter(tags__name=tag)
    
    # مرتب‌سازی نتایج
    if sort_by == 'newest':
        products = products.order_by('-created_at')
    elif sort_by == 'price_asc':
        products = products.order_by('price')
    elif sort_by == 'price_desc':
        products = products.order_by('-price')
    elif sort_by == 'popular':
        
        products = products.order_by('-star')
    elif sort_by == 'rating':
        products = products.order_by('-star')
    else:
        # مرتب‌سازی پیش‌فرض
        products = products.order_by('-created_at')
    
    # صفحه‌بندی نتایج
    paginator = Paginator(products, 20)  # 20 محصول در هر صفحه
    try:
        products_page = paginator.page(page)
    except PageNotAnInteger:
        products_page = paginator.page(1)
    except EmptyPage:
        products_page = paginator.page(paginator.num_pages)
    
    # گرفتن همه دسته‌بندی‌ها برای نمایش در فیلترها
    categories = Category.objects.all()
    
    context = {
        'products': products_page,
        'query': query,
        'selected_category': category,
        'min_price': min_price,
        'max_price': max_price,
        'brand': brand,
        'sort_by': sort_by,
        'tag': tag,
        'categories': categories,
    }
    
    return render(request, 'search_results.html', context)