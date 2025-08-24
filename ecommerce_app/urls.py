from django.urls import path
from django.contrib.auth import views as auth_views
from .views import (
    product_list, signup, user_dashboard, add_to_cart, cart_view,
    remove_from_cart, checkout, order_success, like_product, dislike_product, send_feedback
)

urlpatterns = [
    
    path('', product_list, name='product_list'),

    
    path('signup/', signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(
        template_name='ecommerce_app/login.html',
        redirect_authenticated_user=True
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='product_list'), name='logout'),

    
    path('dashboard/', user_dashboard, name='dashboard'),

    
    path('add-to-cart/<int:product_id>/', add_to_cart, name='add_to_cart'),
    path('cart/', cart_view, name='cart'),
    path('remove-from-cart/<int:product_id>/', remove_from_cart, name='remove_from_cart'),
    path('checkout/', checkout, name='checkout'),
    path('order-success/<int:order_id>/<int:total_price>/', order_success, name='order_success'),

    
    path('like/<int:product_id>/', like_product, name='like_product'),
    path('dislike/<int:product_id>/', dislike_product, name='dislike_product'),

    
    path('send-feedback/', send_feedback, name='send_feedback'),
]
