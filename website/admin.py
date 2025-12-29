
from flask import Blueprint, render_template, flash, current_app, send_from_directory, request, redirect, url_for, abort
from flask_login import login_required, current_user
from .forms import ShopItemsForm, OrderForm
from werkzeug.utils import secure_filename
from .models import Product, Order, Customer
from . import db
import os

admin = Blueprint('admin', __name__)


def _is_admin_user():
    """Return True if the current_user is authenticated and either in ADMIN_EMAILS or has id == 1."""
    try:
        if not current_user.is_authenticated:
            return False
        admin_emails = current_app.config.get('ADMIN_EMAILS', [])
        if getattr(current_user, 'email', None) in admin_emails:
            return True
        return int(current_user.get_id()) == 1
    except Exception:
        return False

@admin.route('/media/<path:filename>')
def get_image(filename):
    # Serve images from the app's media directory
    media_dir = os.path.join(current_app.root_path, 'media')
    return send_from_directory(media_dir, filename)

@admin.route('/add-shop-items', methods=['GET', 'POST'])
@login_required
def add_shop_items():
    if _is_admin_user():
        form = ShopItemsForm()
        # Log form data for debugging
        current_app.logger.debug(f"add_shop_items: form data={request.form}, files={list(request.files.keys())}")
        if form.validate_on_submit():
            current_app.logger.debug("add_shop_items: form validated successfully")
            product_name = form.product_name.data
            current_price = form.current_price.data
            previous_price = form.previous_price.data
            in_stock = form.in_stock.data
            flash_sale = form.flash_sale.data

            file = form.product_picture.data

            file_name = secure_filename(file.filename)

            # Ensure media directory exists inside the project
            media_dir = os.path.join(current_app.root_path, 'media')
            os.makedirs(media_dir, exist_ok=True)
            abs_file_path = os.path.join(media_dir, file_name)

            # Save file to disk
            file.save(abs_file_path)

            new_shop_item = Product()
            new_shop_item.product_name = product_name
            new_shop_item.current_price = current_price
            new_shop_item.previous_price = previous_price
            new_shop_item.in_stock = in_stock
            new_shop_item.flash_sale = flash_sale

            # Store only the filename in DB; generate URL with url_for in templates
            new_shop_item.product_picture = file_name

            try:
                db.session.add(new_shop_item)
                db.session.commit()
                flash(f'{product_name} added Successfully')
                print('Product Added')
                return render_template('add_shop_items.html', form=form)
            except Exception as e:
                print(e)
                flash('Product Not Added!!')

        # If POST and validation failed, log and flash errors to help debugging
        if request.method == 'POST' and form.errors:
            current_app.logger.warning(f"add_shop_items: validation failed with errors={form.errors}")
            flash('Erreur de validation du formulaire: ' + ', '.join([f"{k}: {v[0]}" for k,v in form.errors.items()]))
        return render_template('add_shop_items.html', form=form)

    return render_template('404.html')

@admin.route('/shop-items', methods=['GET', 'POST'])
@login_required
def shop_items():
    if current_user.id == 1:
        items = Product.query.order_by(Product.date_added).all()
        return render_template('shop_items.html', items=items)
    return render_template('404.html')

@admin.route('/update-item/<int:item_id>', methods=['GET', 'POST'])
@login_required
def update_item(item_id):
    if not _is_admin_user():
        abort(403)

    item = Product.query.get_or_404(item_id)
    form = ShopItemsForm(obj=item)  # Pré-remplit automatiquement tous les champs !

    if form.validate_on_submit():
        # Mise à jour des champs texte/nombre/booléen
        item.product_name = form.product_name.data
        item.current_price = form.current_price.data
        item.previous_price = form.previous_price.data
        item.in_stock = form.in_stock.data
        item.flash_sale = form.flash_sale.data

        # Gestion de l'image : seulement si un nouveau fichier est uploadé
        if form.product_picture.data and form.product_picture.data.filename:
            file = form.product_picture.data
            file_name = secure_filename(file.filename)
            media_dir = os.path.join(current_app.root_path, 'media')
            os.makedirs(media_dir, exist_ok=True)
            file_path = os.path.join(media_dir, file_name)
            file.save(file_path)
            item.product_picture = file_name

        try:
            db.session.commit()
            flash(f'{item.product_name} mis à jour avec succès !', 'success')
            return redirect(url_for('admin.shop_items'))
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Erreur mise à jour produit {item_id}: {e}")
            flash('Erreur lors de la mise à jour du produit.', 'danger')

    # Si GET ou validation échouée, on affiche le formulaire pré-rempli
    return render_template('update_item.html', form=form, item=item)


@admin.route('/delete-item/<int:item_id>', methods=['POST'])  # POST uniquement !
@login_required
def delete_item(item_id):
    if not _is_admin_user():
        abort(403)

    item = Product.query.get_or_404(item_id)

    try:
        # Suppression de l'image du disque si elle existe
        if item.product_picture:
            image_path = os.path.join(current_app.root_path, 'media', item.product_picture)
            if os.path.exists(image_path):
                os.remove(image_path)

        db.session.delete(item)
        db.session.commit()
        flash(f'Produit "{item.product_name}" supprimé avec succès !', 'success')
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Erreur suppression produit {item_id}: {e}")
        flash('Erreur lors de la suppression.', 'danger')

    return redirect(url_for('admin.shop_items'))


@admin.route('/view-orders')
@login_required
def order_view():
    if current_user.id == 1:
        orders = Order.query.all()
        return render_template('view_orders.html', orders=orders)
    return render_template('404.html')

@admin.route('/update-order/<int:order_id>', methods=['GET', 'POST'])
@login_required
def update_order(order_id):
    if current_user.id == 1:
        form = OrderForm()

        order = Order.query.get(order_id)

        if form.validate_on_submit():
            status = form.order_status.data
            order.status = status

            try:
                db.session.commit()
                flash(f'Order {order_id} Updated successfully')
                return redirect('/view-orders')
            except Exception as e:
                print(e)
                flash(f'Order {order_id} not updated')
                return redirect('/view-orders')

        return render_template('order_update.html', form=form)

    return render_template('404.html')

@admin.route('/customers')
@login_required
def display_customers():
    if current_user.id == 1:
        customers = Customer.query.all()
        return render_template('customers.html', customers=customers)
    return render_template('404.html')


@admin.route('/admin-page')
@login_required
def admin_page():
    if current_user.id == 1:
        return render_template('admin.html')
    return render_template('404.html')