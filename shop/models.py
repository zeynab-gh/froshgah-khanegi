from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator
import datetime
from django.core.validators import MaxValueValidator, MinValueValidator
import json
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone





 


class Category(models.Model):
   name = models.CharField(max_length=20)

   def __str__(self):
         return self.name
       

class Customer(models.Model):
     first_name = models.CharField(max_length=20)
     last_name = models.CharField(max_length=30)
     phone = models.CharField(max_length=20)
     email = models.EmailField(max_length=100)
     password = models.CharField(max_length=50)

     def __str__(self):
         return f'{self.first_name} {self.last_name}'
     


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    date_modified = models.DateTimeField(auto_now=True)  # حذف User از اینجا
    phone = models.CharField(max_length=25, blank=True)
    address1 = models.CharField(max_length=250, blank=True)
    address2 = models.CharField(max_length=250, blank=True)
    city = models.CharField(max_length=25, blank=True)
    state = models.CharField(max_length=25, blank=True)
    zipcode = models.CharField(max_length=25, blank=True)
    country = models.CharField(max_length=25, blank=True)  # حذف default=True
   
    def __str__(self):
        return self.user.username

# استفاده از decorator برای خوانایی بهتر
@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

# همچنین برای به روز رسانی پروفایل هنگام ذخیره کاربر
@receiver(post_save, sender=User)
def save_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()




from django.db import models

class Brand(models.Model):
    name = models.CharField(max_length=100)
    
    def __str__(self):
        return self.name

class Tag(models.Model):
    name = models.CharField(max_length=100)
    
    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length=60)
    description = models.CharField(max_length=500, default='', blank=True, null=True)
    price = models.DecimalField(default=0, decimal_places=0, max_digits=12)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, default=1)
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, blank=True)  # اضافه کردن برند
    tags = models.ManyToManyField(Tag, blank=True)  # اضافه کردن تگ‌ها
    image = models.ImageField(upload_to='upload/product/')
    star = models.IntegerField(default=0, validators=[MaxValueValidator(5), MinValueValidator(0)])
    is_sale = models.BooleanField(default=False)
    sale_price = models.DecimalField(default=0, decimal_places=0, max_digits=12)
    created_at = models.DateTimeField(auto_now_add=True)
    views = models.PositiveIntegerField(default=0)  # برای مرتب‌سازی محبوبیت
    # فیلد جدید برای ویژگی‌ها
    features = models.JSONField(default=dict, blank=True, null=True)
    
    def __str__(self):
        return self.name   
    
    def discount_percent(self):
        if self.is_sale and self.price > 0:
            discount = ((self.price - self.sale_price) / self.price) * 100
            return int(discount)
        return 0
    
    def features_list(self):
        """تبدیل ویژگی‌های JSON به لیست برای نمایش آسان‌تر"""
        if self.features:
            return [f"{key}: {value}" for key, value in self.features.items()]
        return []
    
    class Meta:
        ordering = ['-created_at']  # اضافه کردن متا کلاس برای مرتب‌سازی
        verbose_name = 'محصول'
        verbose_name_plural = 'محصولات'


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='additional_images')
    image = models.ImageField(upload_to='upload/product/additional/')
    caption = models.CharField(max_length=100, blank=True, null=True)  # عنوان عکس مثلا "نمای بیرونی" یا "داخل یخچال"
    order = models.IntegerField(default=0)  # برای ترتیب نمایش
    
    class Meta:
        ordering = ['order']
    
    def __str__(self):
        return f"{self.caption} - {self.product.name}"



class Order(models.Model):
     product = models.ForeignKey(Product, on_delete= models.CASCADE)
     customer = models.ForeignKey(Customer, on_delete= models.CASCADE)
     quantity = models.IntegerField(default= 1)
     address = models.CharField(default= '', blank= True)
     phone = models.CharField(max_length= 20, blank=True)
     date = models.DateField(default=datetime.datetime.today())
     status = models.BooleanField(default=False)

     def __str__(self):
          return self.product


  