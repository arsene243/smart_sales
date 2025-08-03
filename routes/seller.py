from flask import Blueprint, render_template, redirect, url_for, flash, request, send_file, jsonify
from flask_login import login_required, current_user
from forms.product_forms import ProductForm
from utils.csv_handler import CSVHandler
from utils.pdf_generator import PDFGenerator
from datetime import datetime, timedelta
import os

seller_bp = Blueprint('seller', __name__)

@seller_bp.route('/dashboard')
@login_required
def dashboard():
    """Tableau de bord du vendeur"""
    if current_user.role != 'vendeur':
        flash('Accès réservé aux vendeurs.', 'danger')
        return redirect(url_for('index'))
    
    # Importer localement pour éviter l'import circulaire
    from models.product import Product
    from models.user import Purchase
    
    # Statistiques
    total_products = Product.query.count()
    low_stock = Product.query.filter(Product.quantite_stock <= Product.seuil_alerte).count()
    
    # Ventes récentes (7 derniers jours pour cohérence avec le dashboard)
    today = datetime.now().date()
    week_ago = today - timedelta(days=7)
    recent_sales = Purchase.query.filter(
        Purchase.date_achat >= week_ago
    ).count()
    
    # Chiffre d'affaires récent (7 derniers jours)
    recent_revenue = sum(p.montant_total for p in Purchase.query.filter(
        Purchase.date_achat >= week_ago
    ).all())
    
    return render_template('seller/dashboard.html',
                         total_products=total_products,
                         low_stock=low_stock,
                         today_sales=recent_sales,
                         today_revenue=recent_revenue)

@seller_bp.route('/products')
@login_required
def products_list():
    """Liste des produits"""
    if current_user.role != 'vendeur':
        flash('Accès réservé aux vendeurs.', 'danger')
        return redirect(url_for('index'))
    
    from models.product import Product
    from database import db
    
    # Synchroniser les produits avec les données CSV si nécessaire
    sync_products_from_csv()
    
    products = Product.query.all()
    
    # Calculer les statistiques
    stats = {
        'total_products': len(products),
        'out_of_stock': len([p for p in products if p.en_rupture]),
        'low_stock': len([p for p in products if p.is_low_stock() and not p.en_rupture]),
        'total_value': sum(p.calculate_value() for p in products)
    }
    
    return render_template('seller/products_list.html', products=products, stats=stats)

def sync_products_from_csv():
    """Synchroniser les produits depuis le CSV de ventes"""
    from models.product import Product
    from database import db
    
    csv_handler = CSVHandler()
    csv_products = csv_handler.get_products_by_category()
    
    if not csv_products:
        return
    
    # Vérifier si nous avons déjà des produits basés sur le CSV
    existing_products = {p.nom for p in Product.query.all()}
    
    # Si nous n'avons que les 3 produits de test, les synchroniser avec le CSV
    test_products = {'Smartphone Samsung', 'Chaussures Nike', 'Parfum Chanel'}
    if existing_products == test_products or len(existing_products) < 10:
        
        # Ajouter les nouveaux produits depuis le CSV
        for category, products in csv_products.items():
            for product_data in products:
                if product_data['nom'] not in existing_products:
                    # Créer le nouveau produit
                    new_product = Product(
                        nom=product_data['nom'],
                        categorie=category,
                        prix_unitaire=product_data['prix'],
                        quantite_stock=50,  # Stock par défaut
                        unite_mesure='unité',
                        seuil_alerte=10,
                        description=f"Produit {product_data['nom']} de la catégorie {category}"
                    )
                    
                    db.session.add(new_product)
                    existing_products.add(product_data['nom'])
        
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            print(f"Erreur synchronisation produits: {e}")

@seller_bp.route('/add_product', methods=['GET', 'POST'])
@login_required
def add_product():
    """Ajouter un nouveau produit"""
    if current_user.role != 'vendeur':
        flash('Accès réservé aux vendeurs.', 'danger')
        return redirect(url_for('index'))
    
    from database import db
    from models.product import Product
    
    form = ProductForm()
    
    # Définir les choix de catégories
    categories = [
        'Electronic accessories',
        'Fashion accessories',
        'Food and beverages',
        'Health and beauty',
        'Home and lifestyle',
        'Sports and travel'
    ]
    form.categorie.choices = [(cat, cat) for cat in categories]
    
    if request.method == 'POST' and form.validate_on_submit():
        try:
            # Créer le nouveau produit
            product = Product(
                nom=form.nom.data,
                categorie=form.categorie.data,
                prix_unitaire=form.prix_unitaire.data,
                quantite_stock=form.quantite_stock.data,
                unite_mesure=form.unite_mesure.data,
                seuil_alerte=form.seuil_alerte.data,
                description=form.description.data
            )
            
            db.session.add(product)
            db.session.commit()
            
            flash(f'Produit "{product.nom}" ajouté avec succès!', 'success')
            return redirect(url_for('seller.products_list'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Erreur lors de l\'ajout du produit: {str(e)}', 'danger')
    
    return render_template('seller/product_form.html', form=form, title="Ajouter un produit")

@seller_bp.route('/edit_product/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_product(id):
    """Modifier un produit"""
    if current_user.role != 'vendeur':
        flash('Accès réservé aux vendeurs.', 'danger')
        return redirect(url_for('index'))
    
    from database import db
    from models.product import Product
    
    product = Product.query.get_or_404(id)
    form = ProductForm(obj=product)
    
    # Définir les choix de catégories
    categories = [
        'Electronic accessories',
        'Fashion accessories',
        'Food and beverages',
        'Health and beauty',
        'Home and lifestyle',
        'Sports and travel'
    ]
    form.categorie.choices = [(cat, cat) for cat in categories]
    
    if form.validate_on_submit():
        product.nom = form.nom.data
        product.categorie = form.categorie.data
        product.prix_unitaire = form.prix_unitaire.data
        product.quantite_stock = form.quantite_stock.data
        product.unite_mesure = form.unite_mesure.data
        product.seuil_alerte = form.seuil_alerte.data
        product.description = form.description.data
        product.derniere_modification = datetime.utcnow()
        
        db.session.commit()
        flash(f'Produit "{product.nom}" modifié avec succès!', 'success')
        return redirect(url_for('seller.products_list'))
    
    return render_template('seller/product_form.html', form=form, product=product, title="Modifier le produit")

@seller_bp.route('/delete_product/<int:id>')
@login_required
def delete_product(id):
    """Supprimer un produit"""
    if current_user.role != 'vendeur':
        flash('Accès réservé aux vendeurs.', 'danger')
        return redirect(url_for('index'))
    
    from database import db
    from models.product import Product
    
    product = Product.query.get_or_404(id)
    nom = product.nom
    
    try:
        db.session.delete(product)
        db.session.commit()
        flash(f'Produit "{nom}" supprimé avec succès!', 'success')
    except Exception as e:
        flash(f'Erreur lors de la suppression: {str(e)}', 'danger')
    
    return redirect(url_for('seller.products_list'))

@seller_bp.route('/sales_history')
@login_required
def sales_history():
    """Historique des ventes"""
    if current_user.role != 'vendeur':
        flash('Accès réservé aux vendeurs.', 'danger')
        return redirect(url_for('index'))
    
    # Récupérer les achats depuis la base de données
    from models.user import Purchase
    
    sales = Purchase.query.order_by(Purchase.date_achat.desc()).all()
    
    # Calculer les statistiques
    total_montant = sum(sale.montant_total for sale in sales)
    
    # Ventes récentes (7 derniers jours pour cohérence)
    today = datetime.now().date()
    week_ago = today - timedelta(days=7)
    recent_sales = [sale for sale in sales if sale.date_achat.date() >= week_ago]
    
    stats = {
        'total_ventes': len(sales),
        'montant_total': total_montant,
        'panier_moyen': total_montant / len(sales) if sales else 0,
        'ventes_jour': len(recent_sales)  # Ventes des 7 derniers jours
    }
    
    return render_template('seller/sales_list.html', sales=sales, stats=stats)

@seller_bp.route('/sale_detail/<int:sale_id>')
@login_required
def sale_detail(sale_id):
    """Détails d'une vente"""
    if current_user.role != 'vendeur':
        flash('Accès réservé aux vendeurs.', 'danger')
        return redirect(url_for('index'))
    
    from models.user import Purchase
    
    sale = Purchase.query.get_or_404(sale_id)
    
    return render_template('seller/sale_detail.html', sale=sale)

@seller_bp.route('/generate_invoice/<int:sale_id>')
@login_required
def generate_invoice(sale_id):
    """Générer une facture PDF"""
    if current_user.role != 'vendeur':
        flash('Accès réservé aux vendeurs.', 'danger')
        return redirect(url_for('index'))
    
    from models.user import Purchase
    from utils.pdf_generator import PDFGenerator
    
    sale = Purchase.query.get_or_404(sale_id)
    
    try:
        pdf_generator = PDFGenerator()
        pdf_path = pdf_generator.generate_invoice(sale)
        
        if pdf_path:
            # Mettre à jour le chemin de la facture
            sale.chemin_facture = pdf_path
            from database import db
            db.session.commit()
            
            flash('Facture générée avec succès!', 'success')
        else:
            flash('Erreur lors de la génération de la facture.', 'danger')
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'danger')
    
    return redirect(url_for('seller.sales_history'))

@seller_bp.route('/notifications')
@login_required
def notifications():
    """Page des notifications"""
    if current_user.role != 'vendeur':
        flash('Accès réservé aux vendeurs.', 'danger')
        return redirect(url_for('index'))
    
    return render_template('seller/notifications.html')

@seller_bp.route('/clear_history', methods=['POST'])
@login_required
def clear_history():
    """Vider l'historique des ventes"""
    if current_user.role != 'vendeur':
        flash('Accès réservé aux vendeurs.', 'danger')
        return redirect(url_for('index'))
    
    csv_handler = CSVHandler()
    if csv_handler.clear_all_sales():
        flash('Historique des ventes supprimé avec succès.', 'success')
    else:
        flash('Erreur lors de la suppression de l\'historique.', 'danger')
    
    return redirect(url_for('seller.sales_history'))