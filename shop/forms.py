from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django import forms
from .models import Profile


class SingUpForm(UserCreationForm):
    first_name = forms.CharField(
        label="نام",
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'نام خود را وارد کنید',
            'autocomplete': 'given-name'
        })
    )
    
    last_name = forms.CharField(
        label="نام خانوادگی",
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'نام خانوادگی خود را وارد کنید',
            'autocomplete': 'family-name'
        })
    )
    
    email = forms.EmailField(
        label="ایمیل",
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'آدرس ایمیل خود را وارد کنید',
            'autocomplete': 'email'
        })
    )
    
    username = forms.CharField(
        label="نام کاربری",
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'یک نام کاربری انتخاب کنید',
            'autocomplete': 'username'
        })
    )
    
    password1 = forms.CharField(
        label="رمز عبور",
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'رمز عبور خود را وارد کنید',
            'autocomplete': 'new-password'
        }),
    )
    
    password2 = forms.CharField(
        label="تکرار رمز عبور",
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'رمز عبور خود را تکرار کنید',
            'autocomplete': 'new-password'
        }),
    )
    
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'username', 'password1', 'password2')
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("این ایمیل قبلاً ثبت شده است")
        return email
 


class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
        labels = {
            'first_name': 'نام',
            'last_name': 'نام خانوادگی',
            'email': 'ایمیل',
        }
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'نام خود را وارد کنید'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'نام خانوادگی خود را وارد کنید'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'ایمیل خود را وارد کنید'}),
        }

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['phone', 'address1', 'address2', 'city', 'state', 'zipcode', 'country']
        labels = {
            'phone': 'تلفن',
            'address1': 'آدرس ۱',
            'address2': 'آدرس ۲',
            'city': 'شهر',
            'state': 'استان',
            'zipcode': 'کد پستی',
            'country': 'کشور',
        }
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'شماره تلفن خود را وارد کنید'}),
            'address1': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'آدرس خود را وارد کنید'}),
            'address2': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'آدرس تکمیلی (اختیاری)'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'شهر خود را وارد کنید'}),
            'state': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'استان خود را وارد کنید'}),
            'zipcode': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'کد پستی خود را وارد کنید'}),
            'country': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'کشور خود را وارد کنید'}),
        }