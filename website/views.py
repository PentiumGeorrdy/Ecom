from flask import Blueprint, render_template, flash, redirect, request, jsonify, current_app
from .models import Product, Cart, Order
from flask_login import login_required, current_user
from . import db
from intasend import APIService


views = Blueprint('views', __name__)

API_PUBLISHABLE_KEY = 'ISPubKey_test_ca0331cb-8a01-4510-a711-e2260071ccb8'

API_TOKEN = 'ISSecretKey_test_c6f63b6f-06f6-441d-b5f0-dec432e2a0bd'


@views.route('/')
def home():
    # Récupère TOUS les produits au lieu de seulement ceux en flash_sale
    items = Product.query.all()  # <-- C'est la seule ligne qui change !

    # Ou si tu veux garder les flash sale en premier, puis les autres :
    # flash_items = Product.query.filter_by(flash_sale=True).all()
    # other_items = Product.query.filter_by(flash_sale=False).all()
    # items = flash_items + other_items

    cart = []
    if current_user.is_authenticated:
        cart = Cart.query.filter_by(customer_link=current_user.id).all()

    return render_template('home.html', items=items, cart=cart)

@views.route('/add-to-cart/<int:item_id>')
@login_required
def add_to_cart(item_id):
    item_to_add = Product.query.get(item_id)
    item_exists = Cart.query.filter_by(product_link=item_id, customer_link=current_user.id).first()
    if item_exists:
        try:
            item_exists.quantity = item_exists.quantity + 1
            db.session.commit()
            flash(f' Quantity of { item_exists.product.product_name } has been updated')
            return redirect(request.referrer)
        except Exception as e:
            print('Quantity not Updated', e)
            flash(f'Quantity of { item_exists.product.product_name } not updated')
            return redirect(request.referrer)

    new_cart_item = Cart()
    new_cart_item.quantity = 1
    new_cart_item.product_link = item_to_add.id
    new_cart_item.customer_link = current_user.id

    try:
        db.session.add(new_cart_item)
        db.session.commit()
        flash(f'{new_cart_item.product.product_name} added to cart')
    except Exception as e:
        print('Item not added to cart', e)
        flash(f'{new_cart_item.product.product_name} has not been added to cart')

    return redirect(request.referrer)


@views.route('/cart')
@login_required
def show_cart():
    cart = Cart.query.filter_by(customer_link=current_user.id).all()
    amount = 0
    for item in cart:
        amount += item.product.current_price * item.quantity

    return render_template('cart.html', cart=cart, amount=amount, total=amount+200)


@views.route('/pluscart')
@login_required
def plus_cart():
    cart_id = request.args.get('cart_id')
    cart_item = Cart.query.filter_by(id=cart_id, customer_link=current_user.id).first()

    if not cart_item:
        return jsonify({'error': 'Article non trouvé'}), 404

    cart_item.quantity += 1
    db.session.commit()

    # Recalcul des totaux
    customer_cart = Cart.query.filter_by(customer_link=current_user.id).all()
    amount = sum(item.product.current_price * item.quantity for item in customer_cart)
    total = amount + 200

    return jsonify({
        'quantity': cart_item.quantity,
        'amount': amount,
        'total': total,
        'price': cart_item.product.current_price  # Important pour le sous-total
    })


@views.route('/minuscart')
@login_required
def minus_cart():
    cart_id = request.args.get('cart_id')
    cart_item = Cart.query.filter_by(id=cart_id, customer_link=current_user.id).first()

    if not cart_item:
        return jsonify({'error': 'Article non trouvé'}), 404

    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        db.session.commit()
    # Sinon, on laisse à 1 (ou tu peux choisir de supprimer)

    customer_cart = Cart.query.filter_by(customer_link=current_user.id).all()
    amount = sum(item.product.current_price * item.quantity for item in customer_cart)
    total = amount + 200

    return jsonify({
        'quantity': cart_item.quantity,
        'amount': amount,
        'total': total,
        'price': cart_item.product.current_price
    })


@views.route('/removecart')
@login_required
def remove_cart():
    cart_id = request.args.get('cart_id')
    cart_item = Cart.query.filter_by(id=cart_id, customer_link=current_user.id).first()

    if not cart_item:
        return jsonify({'error': 'Article non trouvé'}), 404

    db.session.delete(cart_item)
    db.session.commit()

    customer_cart = Cart.query.filter_by(customer_link=current_user.id).all()
    amount = sum(item.product.current_price * item.quantity for item in customer_cart)
    total = amount + 200

    return jsonify({
        'amount': amount,
        'total': total
    })


@views.route('/place-order', methods=['GET', 'POST'])
@login_required
def place_order():
    customer_cart = Cart.query.filter_by(customer_link=current_user.id).all()

    if not customer_cart:
        flash('Votre panier est vide.', 'warning')
        return redirect('/cart')

    try:
        for cart_item in customer_cart:
            # Debug : affiche ce qu'on a
            print(f"Article panier : ID={cart_item.id}, quantity={cart_item.quantity}, product_link={cart_item.product_link}")

            product = Product.query.get(cart_item.product_link)
            if not product:
                raise ValueError(f"Produit avec ID {cart_item.product_link} non trouvé")

            if product.in_stock < cart_item.quantity:
                raise ValueError(f"Stock insuffisant pour {product.product_name}")

            order = Order()
            order.quantity = cart_item.quantity
            order.price = product.current_price
            order.status = "Pending"
            order.payment = "N/A"
            order.product_link = cart_item.product_link
            order.customer_link = current_user.id

            db.session.add(order)
            product.in_stock -= cart_item.quantity
            db.session.delete(cart_item)

        db.session.commit()
        flash('Commande passée avec succès ! Redirection vers vos commandes.', 'success')
        return redirect('/orders')

    except Exception as e:
        db.session.rollback()
        error_msg = str(e)
        print("=== ERREUR DETAILLEE COMMANDE ===")
        print(error_msg)
        print("==================================")
        flash(f'Commande non passée : {error_msg}', 'danger')
        return redirect('/cart')

@views.route('/orders')
@login_required
def order():
    orders = Order.query.filter_by(customer_link=current_user.id).all()
    return render_template('orders.html', orders=orders)

@views.route('/search', methods=['GET', 'POST'])
def search():
    search_query = request.args.get('search') or request.form.get('search', '')
    items = []

    if search_query:
        search_query = search_query.strip()
        if search_query:
            items = Product.query.filter(
                Product.product_name.ilike(f'%{search_query}%')
            ).all()

    print(f"RECHERCHE: '{search_query}' → {len(items)} résultats")  # visible dans la console

    return render_template(
        'search.html',
        items=items,
        search_query=search_query or "Aucun terme"
    )
    