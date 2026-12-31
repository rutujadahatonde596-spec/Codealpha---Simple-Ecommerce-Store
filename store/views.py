from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from .models import Order, OrderItem, Product


def _cart_products(request):
    cart = request.session.get("cart", {})
    rows = []
    total = Decimal("0.00")
    for product_id, quantity in cart.items():
        product = Product.objects.filter(pk=product_id).first()
        if product:
            quantity = int(quantity)
            line_total = product.price * quantity
            rows.append({"product": product, "quantity": quantity, "line_total": line_total})
            total += line_total
    return rows, total


def home(request):
    products = Product.objects.all()
    return render(request, "store/home.html", {"products": products})


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, "store/product_detail.html", {"product": product})


def add_to_cart(request, pk):
    if request.method != "POST":
        return redirect("product_detail", pk=pk)
    product = get_object_or_404(Product, pk=pk)
    cart = request.session.get("cart", {})
    current = int(cart.get(str(pk), 0))
    if current < product.stock:
        cart[str(pk)] = current + 1
        request.session["cart"] = cart
        messages.success(request, f"{product.name} added to your cart.")
    else:
        messages.warning(request, "Sorry, the available stock limit has been reached.")
    return redirect("cart")


def cart_detail(request):
    rows, total = _cart_products(request)
    return render(request, "store/cart.html", {"rows": rows, "total": total})


def update_cart(request, pk):
    if request.method == "POST":
        product = get_object_or_404(Product, pk=pk)
        try:
            quantity = int(request.POST.get("quantity", "1"))
        except ValueError:
            quantity = 1
        cart = request.session.get("cart", {})
        if quantity <= 0:
            cart.pop(str(pk), None)
        elif quantity <= product.stock:
            cart[str(pk)] = quantity
        else:
            messages.warning(request, f"Only {product.stock} item(s) are available.")
        request.session["cart"] = cart
    return redirect("cart")


def remove_from_cart(request, pk):
    if request.method == "POST":
        cart = request.session.get("cart", {})
        cart.pop(str(pk), None)
        request.session["cart"] = cart
        messages.info(request, "Item removed from cart.")
    return redirect("cart")


@login_required
def checkout(request):
    rows, total = _cart_products(request)
    if not rows:
        messages.info(request, "Your cart is empty.")
        return redirect("home")

    if request.method == "POST":
        full_name = request.POST.get("full_name", "").strip()
        email = request.POST.get("email", "").strip()
        address = request.POST.get("address", "").strip()
        if not full_name or not email or not address:
            messages.error(request, "Please complete all checkout fields.")
            return render(request, "store/checkout.html", {"rows": rows, "total": total})

        with transaction.atomic():
            # Re-check stock before creating the order.
            for row in rows:
                product = Product.objects.select_for_update().get(pk=row["product"].pk)
                if product.stock < row["quantity"]:
                    messages.error(request, f"Not enough stock for {product.name}. Please update your cart.")
                    return redirect("cart")

            order = Order.objects.create(
                user=request.user,
                full_name=full_name,
                email=email,
                address=address,
                total=total,
            )
            for row in rows:
                product = Product.objects.get(pk=row["product"].pk)
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    product_name=product.name,
                    price=product.price,
                    quantity=row["quantity"],
                )
                product.stock -= row["quantity"]
                product.save(update_fields=["stock"])

        request.session["cart"] = {}
        return redirect("order_success", order_id=order.pk)

    return render(request, "store/checkout.html", {"rows": rows, "total": total})


@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    return render(request, "store/order_success.html", {"order": order})


def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Your account has been created.")
            return redirect("home")
    else:
        form = UserCreationForm()
    return render(request, "store/register.html", {"form": form})
