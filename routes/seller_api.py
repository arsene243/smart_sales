from flask import jsonify, request
from flask_login import login_required, current_user
from models.product import Product
from database import db
from routes.seller import seller_bp

@seller_bp.route('/api/products', methods=['POST'])
@login_required
def api_add_product():
    """API pour ajouter un produit via AJAX"""
    if current_user.role != 'vendeur':
        return jsonify({'success': False, 'message': 'Accès non autorisé'}), 403
    
    try:
        data = request.get_json() or request.form
        
        # Validation
        required_fields = ['nom', 'categorie', 'prix_unitaire', 'quantite_stock']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({
                    'success': False, 
                    'message': f'Le champ {field} est obligatoire'
                }), 400
        
        # Créer le produit
        product = Product(
            nom=data['nom'],
            categorie=data['categorie'],
            prix_unitaire=float(data['prix_unitaire']),
            quantite_stock=int(data['quantite_stock']),
            unite_mesure=data.get('unite_mesure', 'unité'),
            seuil_alerte=int(data.get('seuil_alerte', 10)),
            description=data.get('description', '')
        )
        
        db.session.add(product)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Produit "{product.nom}" ajouté avec succès!',
            'product': {
                'id': product.id,
                'nom': product.nom,
                'prix': product.prix_unitaire,
                'stock': product.quantite_stock
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erreur: {str(e)}'
        }), 500

@seller_bp.route('/api/products/<int:id>', methods=['PUT'])
@login_required
def api_update_product(id):
    """API pour modifier un produit"""
    if current_user.role != 'vendeur':
        return jsonify({'success': False, 'message': 'Accès non autorisé'}), 403
    
    product = Product.query.get_or_404(id)
    data = request.get_json()
    
    try:
        if 'nom' in data:
            product.nom = data['nom']
        if 'prix_unitaire' in data:
            product.prix_unitaire = float(data['prix_unitaire'])
        if 'quantite_stock' in data:
            product.quantite_stock = int(data['quantite_stock'])
        if 'seuil_alerte' in data:
            product.seuil_alerte = int(data['seuil_alerte'])
        if 'description' in data:
            product.description = data['description']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Produit mis à jour avec succès'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erreur: {str(e)}'
        }), 500

@seller_bp.route('/api/products/<int:id>', methods=['DELETE'])
@login_required
def api_delete_product(id):
    """API pour supprimer un produit"""
    if current_user.role != 'vendeur':
        return jsonify({'success': False, 'message': 'Accès non autorisé'}), 403
    
    product = Product.query.get_or_404(id)
    
    try:
        db.session.delete(product)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Produit supprimé avec succès'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erreur: {str(e)}'
        }), 500