from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CheckoutForm, ContactMessageForm, RegisterForm, TableBookingForm
from .models import MenuItem, Order, OrderItem, Restaurant


def _cart(request):
    return request.session.setdefault("cart", {})


def _cart_items(cart):
    item_ids = [int(item_id) for item_id in cart.keys()]
    items = MenuItem.objects.filter(id__in=item_ids).select_related("restaurant")
    rows = []
    total = Decimal("0.00")
    for item in items:
        quantity = int(cart[str(item.id)])
        subtotal = item.price * quantity
        total += subtotal
        rows.append({"item": item, "quantity": quantity, "subtotal": subtotal})
    return rows, total


def home(request):
    popular_items = MenuItem.objects.filter(is_popular=True).select_related("restaurant")[:6]
    restaurants = Restaurant.objects.all()[:4]
    stats = {
        "restaurants": Restaurant.objects.count(),
        "items": MenuItem.objects.count(),
        "orders": Order.objects.count(),
    }
    booking_form = TableBookingForm(prefix="booking")
    contact_form = ContactMessageForm(prefix="contact")

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "booking":
            booking_form = TableBookingForm(request.POST, prefix="booking")
            if booking_form.is_valid():
                booking_form.save()
                messages.success(request, "Your table booking request has been saved.")
                return redirect("home")
        elif action == "contact":
            contact_form = ContactMessageForm(request.POST, prefix="contact")
            if contact_form.is_valid():
                contact_form.save()
                messages.success(request, "Your message has been sent.")
                return redirect("home")

    return render(
        request,
        "orders/home.html",
        {
            "popular_items": popular_items,
            "restaurants": restaurants,
            "stats": stats,
            "booking_form": booking_form,
            "contact_form": contact_form,
        },
    )


def menu(request):
    selected_category = request.GET.get("category", "")
    query = request.GET.get("q", "").strip()
    items = MenuItem.objects.select_related("restaurant")
    if selected_category:
        items = items.filter(category=selected_category)
    if query:
        items = items.filter(name__icontains=query)
    return render(
        request,
        "orders/menu.html",
        {
            "items": items,
            "categories": MenuItem.CATEGORY_CHOICES,
            "selected_category": selected_category,
            "query": query,
        },
    )


@login_required
def dashboard(request):
    orders = request.user.orders.prefetch_related("items__menu_item")[:5]
    total_spent = sum(order.total for order in request.user.orders.all())
    cart_rows, cart_total = _cart_items(_cart(request))
    return render(
        request,
        "orders/dashboard.html",
        {
            "orders": orders,
            "total_spent": total_spent,
            "cart_count": sum(row["quantity"] for row in cart_rows),
            "cart_total": cart_total,
            "popular_items": MenuItem.objects.filter(is_popular=True)[:4],
        },
    )


def add_to_cart(request, item_id):
    item = get_object_or_404(MenuItem, id=item_id)
    cart = _cart(request)
    cart[str(item.id)] = cart.get(str(item.id), 0) + 1
    request.session.modified = True
    messages.success(request, f"{item.name} added to cart.")
    return redirect(request.META.get("HTTP_REFERER", "menu"))


def remove_from_cart(request, item_id):
    cart = _cart(request)
    cart.pop(str(item_id), None)
    request.session.modified = True
    messages.info(request, "Item removed from cart.")
    return redirect("cart")


def cart(request):
    rows, total = _cart_items(_cart(request))
    return render(request, "orders/cart.html", {"cart_rows": rows, "total": total})


@login_required
def checkout(request):
    rows, total = _cart_items(_cart(request))
    if not rows:
        messages.warning(request, "Your cart is empty.")
        return redirect("menu")

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = Order.objects.create(user=request.user, total=total, **form.cleaned_data)
            for row in rows:
                OrderItem.objects.create(
                    order=order,
                    menu_item=row["item"],
                    quantity=row["quantity"],
                    price=row["item"].price,
                )
            request.session["cart"] = {}
            messages.success(request, "Order placed successfully.")
            return redirect("order_detail", order_id=order.id)
    else:
        form = CheckoutForm(
            initial={
                "full_name": request.user.get_full_name() or request.user.username,
            }
        )
    return render(request, "orders/checkout.html", {"form": form, "cart_rows": rows, "total": total})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(
        Order.objects.prefetch_related("items__menu_item"),
        id=order_id,
        user=request.user,
    )
    return render(request, "orders/order_detail.html", {"order": order})


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome to Foodie.")
            return redirect("dashboard")
    else:
        form = RegisterForm()
    return render(request, "orders/register.html", {"form": form})
