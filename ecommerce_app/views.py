from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from .models import Product, Cart, Order, UserInteraction
import numpy as np
import json
import random
from .calculations import calculate_total_price  



@csrf_exempt
@login_required
def send_feedback(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body.decode('utf-8'))
            product_id = data.get('product_id')
            action = data.get('action')

            if not product_id or action not in ['like', 'dislike']:
                return JsonResponse({'success': False, 'error': 'Invalid data'}, status=400)

            product = get_object_or_404(Product, id=product_id)

            
            interaction, created = UserInteraction.objects.get_or_create(
                user=request.user, product=product
            )
            interaction.liked = True if action == 'like' else False
            interaction.save()

            return JsonResponse({'success': True, 'message': 'Feedback recorded'})

        except json.JSONDecodeError:
            return JsonResponse({'success': False, 'error': 'Invalid JSON format'}, status=400)

    return JsonResponse({'success': False, 'error': 'Invalid request method'}, status=405)



@login_required
def like_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    interaction, _ = UserInteraction.objects.get_or_create(user=request.user, product=product)
    interaction.liked = True
    interaction.save()
    return JsonResponse({'status': 'liked'})


@login_required
def dislike_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    interaction, _ = UserInteraction.objects.get_or_create(user=request.user, product=product)
    interaction.liked = False
    interaction.save()
    return JsonResponse({'status': 'disliked'})



def product_list(request):
    products = Product.objects.all()
    recommended_products = random.sample(list(products), min(3, len(products)))

    return render(request, 'ecommerce_app/product_list.html', {
        'products': products,
        'recommended_products': recommended_products
    })



def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'ecommerce_app/signup.html', {'form': form})



@login_required
def user_dashboard(request):
    return render(request, 'ecommerce_app/dashboard.html')



@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart, created = Cart.objects.get_or_create(user=request.user, product=product)

    if not created:
        cart.quantity += 1
    cart.save()

    messages.success(request, f'{product.name} added to cart!')
    return redirect('cart')



@login_required
def cart_view(request):
    cart_items = Cart.objects.filter(user=request.user)

    prices = np.array([item.product.price for item in cart_items], dtype=np.float64)
    quantities = np.array([item.quantity for item in cart_items], dtype=np.int32)

    total_price = calculate_total_price(prices, quantities)

    return render(request, 'ecommerce_app/cart.html', {
        'cart_items': cart_items,
        'total_price': total_price
    })



@login_required
def remove_from_cart(request, product_id):
    cart_item = get_object_or_404(Cart, user=request.user, product_id=product_id)
    cart_item.delete()

    messages.success(request, 'Item removed from cart!')
    return redirect('cart')



@login_required
def checkout(request):
    cart_items = Cart.objects.filter(user=request.user)

    if not cart_items.exists():
        messages.error(request, "Your cart is empty!")
        return redirect('cart')

    prices = np.array([item.product.price for item in cart_items], dtype=np.float64)
    quantities = np.array([item.quantity for item in cart_items], dtype=np.int32)

    total_price = float(calculate_total_price(prices, quantities))

    order = Order.objects.create(user=request.user, total_price=total_price)
    cart_items.delete()

    return redirect('order_success', order_id=order.id, total_price=int(total_price))



@login_required
def order_success(request, order_id, total_price):
    return render(request, 'ecommerce_app/order_success.html', {
        'order_id': order_id,
        'total_price': total_price
    })
