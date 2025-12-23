from django.shortcuts import render, redirect, get_object_or_404
from .models import Product
from .forms import ProductForm

# Products + Search 
def products(req):
    query = req.GET.get('search')
    if query:
        products = Product.objects.filter(name__icontains=query)
    else:
        products = Product.objects.all()
    return render(req, "products.html", {"products": products, "query": query})

# Add / Edit / Delete Product 
def add_product(req):
    form = ProductForm(req.POST or None, req.FILES or None)
    if form.is_valid():
        form.save()
        return redirect('products')
    return render(req, "product_form.html", {"form": form, "action": "Add"})

def edit_product(req, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(req.POST or None, req.FILES or None, instance=product)
    if form.is_valid():
        form.save()
        return redirect('products')
    return render(req, "product_form.html", {"form": form, "action": "Edit"})

def delete_product(req, pk):
    product = get_object_or_404(Product, pk=pk)
    if req.method == "POST":
        product.delete()
        return redirect('products')
    return render(req, "delete_confirm.html", {"product": product})

#   Add to Cart 
def add_to_cart(req):
    if req.method == "POST":
        product_id = str(req.POST.get("product_id"))
        product = get_object_or_404(Product, id=product_id)
        cart = req.session.get("cart", {})

        if product_id in cart:
            cart[product_id]["qty"] += 1
        else:
            cart[product_id] = {
                "name": product.name,
                "price": product.price,
                "qty": 1
            }

        req.session["cart"] = cart
    return redirect("products")

# Cart Page
def cart(req):
    cart = req.session.get("cart", {})
    total = sum(item["price"] * item["qty"] for item in cart.values())
    return render(req, "cart.html", {"cart": cart, "total": total})

# Update / Remove
def update_quantity(req):
    if req.method == "POST":
        product_id = str(req.POST.get("product_id"))
        action = req.POST.get("action")
        cart = req.session.get("cart", {})

        if product_id in cart:
            if action == "increase":
                cart[product_id]["qty"] += 1
            elif action == "decrease":
                cart[product_id]["qty"] -= 1
                if cart[product_id]["qty"] <= 0:
                    del cart[product_id]

        req.session["cart"] = cart
    return redirect("cart")

def remove_from_cart(req):
    if req.method == "POST":
        product_id = str(req.POST.get("product_id"))
        cart = req.session.get("cart", {})
        if product_id in cart:
            del cart[product_id]
        req.session["cart"] = cart
    return redirect("cart")
