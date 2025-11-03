from .cart import Cart
from .models import Cart, CartItem


def cart(request):
    return {'cart': Cart(request)}




def cart_items_count(request):
    cart_items_count = 0
    if request.user.is_authenticated:
        try:
            cart = Cart.objects.get(user=request.user, completed=False)
            cart_items_count = CartItem.objects.filter(cart=cart).count()
        except Cart.DoesNotExist:
            pass
    return {'cart_items_count': cart_items_count}