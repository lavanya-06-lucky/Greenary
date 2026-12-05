
import os
import traceback
from decimal import Decimal

import requests

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from flask_login import current_user

from backend.extensions import db
from backend.models.product import Product
from backend.models.order import Order, OrderItem


shop_bp = Blueprint("shop", __name__, url_prefix="/shop")

PERENUAL_API = "https://perenual.com/api/v2/species-list"

PLANT_PRICES = [
    Decimal("99.00"),
    Decimal("149.00"),
    Decimal("199.00"),
    Decimal("249.00"),
    Decimal("299.00")
]


# FETCH PLANTS FROM PERENUAL API

def fetch_plants(search=""):

    api_key = os.getenv("PERENUAL_API_KEY")

    if not api_key:
        return [], "PERENUAL_API_KEY not found in .env file."

    try:

        params = {
            "key": api_key,
            "page": 1
        }

        if search:
            params["q"] = search

        response = requests.get(
            PERENUAL_API,
            params=params,
            timeout=30
        )

        print("\n========== PERENUAL API ==========")
        print("PERENUAL STATUS:", response.status_code)

        response.raise_for_status()

        result = response.json()

        if result.get("error"):
            return [], str(result["error"])

        plants = result.get("data", [])

        if not isinstance(plants, list):
            return [], "Invalid plant data received."

        print("PLANTS RECEIVED:", len(plants))
        print("==================================")

        return plants, None

    except requests.exceptions.HTTPError:

        traceback.print_exc()

        return [], "Perenual API request failed. Check API key and usage limit."

    except Exception as error:

        traceback.print_exc()

        return [], str(error)


# SAVE PLANTS INTO DATABASE

def save_plants(plants):

    saved_products = []

    try:

        for index, item in enumerate(plants):

            common_name = item.get("common_name")

            scientific_names = item.get("scientific_name") or []

            if isinstance(scientific_names, list):
                scientific_name = ", ".join(scientific_names)
            else:
                scientific_name = str(scientific_names)

            name = common_name or scientific_name

            if not name:
                continue

            family = item.get("family") or "Not available"

            description = (
                f"Scientific Name: {scientific_name}. "
                f"Family: {family}."
            )

            default_image = item.get("default_image") or {}

            image_url = (
                default_image.get("medium_url")
                or default_image.get("regular_url")
                or default_image.get("thumbnail")
            )

            product = Product.query.filter(
                db.func.lower(Product.name) == name.lower()
            ).first()

            if product:

                product.description = description

                if image_url:
                    product.image = image_url

            else:

                product = Product(
                    name=name,
                    category="Live Plants",
                    description=description,
                    price=PLANT_PRICES[index % len(PLANT_PRICES)],
                    stock=10,
                    image=image_url
                )

                db.session.add(product)

            saved_products.append(product)

        db.session.commit()

        print("PRODUCTS SAVED:", len(saved_products))

        return saved_products, None

    except Exception as error:

        db.session.rollback()

        traceback.print_exc()

        return [], f"Database Error: {str(error)}"


# SHOP PAGE

@shop_bp.route("/")
def shop_page():

    search = request.args.get("search", "").strip()

    print("\n========== GREENARY SHOP ==========")
    print("SEARCH:", search)

    plants, api_error = fetch_plants(search)

    products = []

    if plants:

        products, save_error = save_plants(plants)

        if save_error:
            api_error = save_error

    elif not api_error:

        api_error = "No plants received from Perenual API."

    print("PRODUCTS DISPLAYED:", len(products))
    print("==================================")

    return render_template(
        "shop.html",
        products=products,
        api_error=api_error
    )


# PRODUCT DETAILS

@shop_bp.route("/product/<int:product_id>")
def product_details_page(product_id):

    product = Product.query.get_or_404(product_id)

    return render_template(
        "product_details.html",
        product=product
    )


# ADD TO CART

@shop_bp.route("/add-to-cart/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):

    product = Product.query.get_or_404(product_id)

    if product.stock <= 0:

        flash("Product is out of stock.", "warning")

        return redirect(
            request.referrer or url_for("shop.shop_page")
        )

    cart = session.get("cart", {})

    product_key = str(product_id)

    try:
        quantity = int(request.form.get("quantity", 1))
    except (ValueError, TypeError):
        quantity = 1

    quantity = max(quantity, 1)

    current_quantity = int(cart.get(product_key, 0))

    if current_quantity + quantity > product.stock:

        flash(
            "Requested quantity is not available.",
            "warning"
        )

    else:

        cart[product_key] = current_quantity + quantity

        session["cart"] = cart
        session.modified = True

        flash(
            "Product added to cart successfully!",
            "success"
        )

    return redirect(
        request.referrer or url_for("shop.shop_page")
    )


# CART PAGE

@shop_bp.route("/cart")
def cart_page():

    cart = session.get("cart", {})

    cart_items = []
    total_amount = Decimal("0.00")
    total_items = 0

    for product_id, quantity in cart.items():

        product = Product.query.get(int(product_id))

        if product:

            quantity = int(quantity)

            subtotal = product.price * quantity

            cart_items.append({
                "product": product,
                "quantity": quantity,
                "subtotal": subtotal
            })

            total_amount += subtotal
            total_items += quantity

    return render_template(
        "cart.html",
        cart_items=cart_items,
        total_items=total_items,
        total_amount=total_amount
    )


# REMOVE FROM CART

@shop_bp.route("/remove-from-cart/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id):

    cart = session.get("cart", {})

    product_key = str(product_id)

    if product_key in cart:

        cart.pop(product_key)

        session["cart"] = cart
        session.modified = True

        flash(
            "Product removed from cart.",
            "info"
        )

    return redirect(url_for("shop.cart_page"))


# CHECKOUT

@shop_bp.route("/checkout", methods=["GET", "POST"])
def checkout_page():

    if not current_user.is_authenticated:

        flash(
            "Please login before placing your order.",
            "warning"
        )

        return redirect(url_for("auth.login_page"))

    # SHOW SUCCESS MESSAGE IN SAME CHECKOUT PAGE

    success_id = request.args.get("success", type=int)

    if success_id:

        order = Order.query.filter_by(
            id=success_id,
            user_id=current_user.id
        ).first_or_404()

        return render_template(
            "checkout.html",
            order_success=True,
            order=order,
            cart_items=[],
            total_items=0,
            total_amount=Decimal("0.00")
        )

    cart = session.get("cart", {})

    cart_items = []
    total_amount = Decimal("0.00")
    total_items = 0

    for product_id, quantity in cart.items():

        product = Product.query.get(int(product_id))

        if product:

            quantity = int(quantity)

            subtotal = product.price * quantity

            cart_items.append({
                "product": product,
                "quantity": quantity,
                "subtotal": subtotal
            })

            total_amount += subtotal
            total_items += quantity

    if request.method == "POST":

        if not cart_items:

            flash("Your cart is empty.", "warning")

            return redirect(url_for("shop.shop_page"))

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()
        city = request.form.get("city", "").strip()
        state = request.form.get("state", "").strip()
        pincode = request.form.get("pincode", "").strip()

        payment_method = request.form.get(
            "payment_method",
            "COD"
        )

        if not all([
            full_name,
            email,
            phone,
            address,
            city,
            state,
            pincode
        ]):

            flash(
                "Please fill in all delivery details.",
                "danger"
            )

            return redirect(url_for("shop.checkout_page"))

        if not phone.isdigit() or len(phone) != 10:

            flash(
                "Enter a valid 10-digit phone number.",
                "danger"
            )

            return redirect(url_for("shop.checkout_page"))

        if not pincode.isdigit() or len(pincode) != 6:

            flash(
                "Enter a valid 6-digit PIN code.",
                "danger"
            )

            return redirect(url_for("shop.checkout_page"))

        # ONLINE PAYMENT NOT YET INTEGRATED

        if payment_method != "COD":

            flash(
                "Online payment is not available yet. Select Cash on Delivery.",
                "warning"
            )

            return redirect(url_for("shop.checkout_page"))

        # CHECK STOCK

        for item in cart_items:

            if item["quantity"] > item["product"].stock:

                flash(
                    f"Insufficient stock for {item['product'].name}.",
                    "warning"
                )

                return redirect(url_for("shop.cart_page"))

        try:

            order = Order(
                user_id=current_user.id,
                full_name=full_name,
                email=email,
                phone=phone,
                address=address,
                city=city,
                state=state,
                pincode=pincode,
                total_amount=total_amount,
                payment_method="COD",
                status="Pending"
            )

            db.session.add(order)

            db.session.flush()

            for item in cart_items:

                product = item["product"]

                quantity = item["quantity"]

                order_item = OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    quantity=quantity,
                    price=product.price
                )

                db.session.add(order_item)

                product.stock -= quantity

            order_id = order.id

            db.session.commit()

            # CLEAR CART AFTER SUCCESSFUL DATABASE SAVE

            session.pop("cart", None)
            session.modified = True

            flash(
                "Your order has been placed successfully!",
                "success"
            )

            return redirect(
                url_for(
                    "shop.checkout_page",
                    success=order_id
                )
            )

        except Exception:

            db.session.rollback()

            traceback.print_exc()

            flash(
                "Order could not be placed. Please try again.",
                "danger"
            )

            return redirect(url_for("shop.checkout_page"))

    return render_template(
        "checkout.html",
        cart_items=cart_items,
        total_items=total_items,
        total_amount=total_amount,
        order_success=False
    )
