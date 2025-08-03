from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from utils.csv_handler import CSVHandler
from datetime import datetime

buyer_bp = Blueprint('buyer', __name__)

@buyer_bp.route('/purchase', methods=['GET', 'POST'])
@login_required
def purchase():
    """Page principale d'achat"""
    # Vérifier que l'utilisateur est bien un acheteur
    if current_user.role != 'acheteur':
        flash('Accès réservé aux acheteurs.', 'danger')
        return redirect(url_for('index'))
    
    # Importer localement pour éviter l'import circulaire
    from models.product import Product
    from database import db
    
    # Synchroniser les produits avec le CSV si nécessaire
    sync_products_from_csv()
    
    # Obtenir les produits depuis la base de données
    products = {}
    all_products = Product.query.filter(Product.quantite_stock > 0).all()
    
    for product in all_products:
        if product.categorie not in products:
            products[product.categorie] = []
        products[product.categorie].append(product)
    
    categories = list(products.keys())
    
    return render_template('buyer/purchase.html', categories=categories, products=products)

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

@buyer_bp.route('/cart')
@login_required
def cart():
    """Page du panier"""
    if current_user.role != 'acheteur':
        flash('Accès réservé aux acheteurs.', 'danger')
        return redirect(url_for('index'))
    
    return render_template('buyer/cart.html')

@buyer_bp.route('/checkout', methods=['POST'])
@login_required
def checkout():
    """Valider l'achat"""
    if current_user.role != 'acheteur':
        return jsonify({'success': False, 'message': 'Accès non autorisé'}), 403
    
    from database import db
    from models.product import Product
    from models.user import Purchase
    
    try:
        data = request.get_json()
        cart_items = data.get('items', [])
        
        if not cart_items:
            return jsonify({'success': False, 'message': 'Panier vide'}), 400
        
        csv_handler = CSVHandler()
        purchases = []
        
        for item in cart_items:
            # Vérifier le stock
            product = Product.query.filter_by(nom=item['name']).first()
            
            if product and product.quantite_stock >= item['quantity']:
                # Mettre à jour le stock
                product.quantite_stock -= item['quantity']
                
                # Créer l'achat
                purchase = Purchase(
                    user_id=current_user.id,
                    product_id=product.id,
                    quantite=item['quantity'],
                    prix_unitaire=item['price'],
                    prix_total=item['price'] * item['quantity']
                )
                db.session.add(purchase)
                purchases.append(purchase)
                
                # Ajouter au CSV
                sale_data = {
                    'Date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'Catégorie produit': item.get('category', 'Non catégorisé'),
                    'Produit': item['name'],
                    'Quantité': item['quantity'],
                    'Prix unitaire': item['price'],
                    'Prix total': item['price'] * item['quantity']
                }
                csv_handler.add_sale(sale_data)
            else:
                db.session.rollback()
                return jsonify({
                    'success': False,
                    'message': f'Stock insuffisant pour {item["name"]}'
                }), 400
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Achat validé avec succès!',
            'total': sum(p.prix_total for p in purchases)
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erreur lors de la validation: {str(e)}'
        }), 500

@buyer_bp.route('/api/validate-purchase', methods=['POST'])
@login_required
def validate_purchase():
    """API pour valider un achat"""
    if current_user.role != 'acheteur':
        return jsonify({'success': False, 'message': 'Accès non autorisé'}), 403
    
    from database import db
    from models.product import Product
    from models.user import Purchase
    
    try:
        data = request.get_json()
        cart_items = data.get('items', [])
        
        if not cart_items:
            return jsonify({'success': False, 'message': 'Panier vide'}), 400
        
        total_amount = 0
        purchase_details = []
        
        for item in cart_items:
            # Vérifier le stock
            product = Product.query.filter_by(nom=item['produit']).first()
            
            if not product:
                return jsonify({
                    'success': False,
                    'message': f'Produit "{item["produit"]}" non trouvé'
                }), 400
            
            if product.quantite_stock < item['quantite']:
                return jsonify({
                    'success': False,
                    'message': f'Stock insuffisant pour {item["produit"]}. Stock disponible: {product.quantite_stock}'
                }), 400
            
            # Calculer le montant
            item_total = item['prix_unitaire'] * item['quantite']
            total_amount += item_total
            
            # Préparer les détails
            purchase_details.append({
                'produit_id': product.id,
                'nom': item['produit'],
                'quantite': item['quantite'],
                'prix_unitaire': item['prix_unitaire'],
                'prix_total': item_total
            })
            
            # Mettre à jour le stock
            product.quantite_stock -= item['quantite']
        
        # Créer l'achat principal
        purchase = Purchase(
            acheteur_id=current_user.id,
            vendeur_id=1,  # ID du vendeur par défaut
            montant_total=total_amount,
            details_produits=purchase_details
        )
        
        # Définir les champs supplémentaires après création
        purchase.statut = 'complete'
        purchase.date_achat = datetime.now()
        
        db.session.add(purchase)
        db.session.commit()
        
        # Générer automatiquement la facture PDF
        try:
            from utils.pdf_generator import PDFGenerator
            pdf_generator = PDFGenerator()
            pdf_path = pdf_generator.generate_invoice(purchase)
            
            # Mettre à jour le chemin de la facture
            purchase.chemin_facture = pdf_path
            db.session.commit()
            
            pdf_generated = True
        except Exception as e:
            print(f"Erreur génération PDF: {e}")
            pdf_generated = False
        
        return jsonify({
            'success': True,
            'message': 'Achat validé avec succès!',
            'total': total_amount,
            'invoice_number': purchase.numero_facture,
            'pdf_generated': pdf_generated,
            'pdf_download_url': f'/buyer/download-invoice/{purchase.numero_facture}' if pdf_generated else None
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erreur lors de la validation: {str(e)}'
        }), 500

@buyer_bp.route('/api/check-stock/<product_name>')
@login_required
def check_stock(product_name):
    """API pour vérifier le stock d'un produit"""
    if current_user.role != 'acheteur':
        return jsonify({'error': 'Accès non autorisé'}), 403
    
    from models.product import Product
    
    product = Product.query.filter_by(nom=product_name).first()
    
    if not product:
        return jsonify({'error': 'Produit non trouvé'}), 404
    
    return jsonify({
        'stock': product.quantite_stock,
        'status': product.get_stock_status(),
        'available': product.quantite_stock > 0
    })

@buyer_bp.route('/download-invoice/<invoice_number>')
@login_required  
def download_invoice(invoice_number):
    """Télécharger une facture PDF"""
    from models.user import Purchase
    from flask import send_file
    import os
    
    # Vérifier que l'utilisateur a le droit d'accéder à cette facture
    purchase = Purchase.query.filter_by(numero_facture=invoice_number).first_or_404()
    
    if current_user.role == 'acheteur' and purchase.acheteur_id != current_user.id:
        flash('Accès non autorisé à cette facture.', 'danger')
        return redirect(url_for('buyer.purchase_history'))
    
    if not purchase.chemin_facture or not os.path.exists(purchase.chemin_facture):
        flash('Facture non trouvée.', 'danger')
        return redirect(url_for('buyer.purchase_history'))
    
    return send_file(purchase.chemin_facture, as_attachment=True, 
                     download_name=f"facture_{invoice_number}.pdf")

@buyer_bp.route('/purchase_history')
@buyer_bp.route('/history')  # Alias pour simplifier
@login_required
def purchase_history():
    """Historique des achats"""
    if current_user.role != 'acheteur':
        flash('Accès réservé aux acheteurs.', 'danger')
        return redirect(url_for('index'))
    
    from models.user import Purchase
    
    # Récupérer les achats de l'utilisateur
    purchases = Purchase.query.filter_by(acheteur_id=current_user.id).order_by(Purchase.date_achat.desc()).all()
    
    return render_template('buyer/history.html', purchases=purchases)