from django.contrib import admin
from . import models
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Profile



admin.site.register(models.Category)
admin.site.register(models.Customer)
admin.site.register(models.Order)




class ProductImageInline(admin.TabularInline):
    model = models.ProductImage
    extra = 3  # تعداد فیلدهای خالی برای اضافه کردن عکس جدید

@admin.register(models.Product)
class ProductAdmin(admin.ModelAdmin):
    inlines = [ProductImageInline]



class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False  # نمی‌توان پروفایل را حذف کرد
    verbose_name_plural = 'پروفایل'
    # fields = ['phone', 'address1', 'address2', 'city', 'state', 'zipcode', 'country']  # می‌توانید فیلدهای خاصی را نمایش دهید

class UserAdmin(BaseUserAdmin):  # استفاده از BaseUserAdmin به جای UserAdmin ساده
    inlines = (ProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff')
    list_filter = ('is_staff', 'is_superuser', 'is_active')
    
    # اگر می‌خواهید فیلدهای خاصی را در صفحه ویرایش کاربر نمایش دهید
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('اطلاعات شخصی', {'fields': ('first_name', 'last_name', 'email')}),
        ('دسترسی‌ها', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('تاریخ‌های مهم', {'fields': ('last_login', 'date_joined')}),
    )

# ثبت مجدد User با UserAdmin سفارشی
admin.site.unregister(User)
admin.site.register(User, UserAdmin)

# همچنین می‌توانید Profile را به صورت جداگانه هم ثبت کنید
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'city', 'country')
    search_fields = ('user__username', 'user__email', 'phone', 'city')
    list_filter = ('country', 'city')