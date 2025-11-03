from django.urls import path
from  . import views



urlpatterns = [
    path('', views.helloworld, name= 'home'),
    path('about/', views.about, name= 'about'),
    path('contact/', views.contact, name= 'contact'),
    path('login/', views.login_user, name= 'login'),
    path('logout/', views.logout_user, name= 'logout'),
    path('signup/', views.signup_user, name= 'signup'),
    path('update_password/', views.update_password, name='update_password'),
    path('update_info/', views.update_info, name='update_info'),  
    path('update-user/', views.update_user, name='update_user'),
    path('product/<int:pk>', views.product, name= 'product'),
    path('category/<str:cat>', views.category, name= 'category'),
   # path('search/', views.advanced_search_view, name='search'),
    path('search/', views.product_search_view, name='product_search')

]

