from django.urls import path
from . import views

app_name = 'payment'

urlpatterns = [
    # سایر URLها...
    path('payment-success/', views.payment_success, name='payment_success'),
    path('payment-success/<int:order_id>/', views.payment_success, name='payment_success'),
    # اگر می‌خواهید بدون order_id هم کار کند:
    path('payment-success/', views.payment_success, name='payment_success_without_id'),
    path('checkout/', views.checkout, name='checkout'),
    path('order/confirm/<int:order_id>/', views.order_confirm, name='order_confirm'),
    path('create_order/', views.create_order, name='create_order'),
    path('save-address/', views.save_address, name='save_address'),
    path('process/<int:order_id>/', views.process_payment, name='process_payment'),
    path('gateway/<int:order_id>/', views.simulated_gateway, name='simulated_gateway'),
    path('process-payment/<int:order_id>/', views.process_simulated_payment, name='process_simulated_payment'),
    path('failed/<int:order_id>/', views.payment_failed, name='payment_failed'),


]
