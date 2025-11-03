// در فایل JavaScript خود
document.addEventListener('DOMContentLoaded', function() {
    // برای تمام دکمه‌های افزودن به سبد خرید
    document.querySelectorAll('.add-to-cart-btn').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const productId = this.dataset.productId;
            const quantity = this.dataset.quantity || 1;
            
            fetch(`/cart/add/${productId}/`, {
                method: 'POST',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': getCookie('csrftoken'),
                },
                body: JSON.stringify({quantity: quantity})
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // به‌روزرسانی آیکون سبد خرید
                    const cartBadge = document.querySelector('.badge.bg-danger');
                    if (cartBadge) {
                        cartBadge.textContent = data.cart_items_count;
                    }
                    alert(data.message);
                } else if (data.login_required) {
                    window.location.href = '/accounts/login/';
                } else {
                    alert(data.message);
                }
            })
            .catch(error => console.error('Error:', error));
        });
    });
    
    // تابع برای دریافت cookie
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
});