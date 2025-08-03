from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from models.product import Product
from database import db

api_bp = Blueprint('api', __name__, url_prefix='/api')

# Routes pour les notifications (pour éviter les erreurs 404)
@api_bp.route('/notifications/count', methods=['GET'])
@login_required
def notifications_count():
    """API pour compter les notifications"""
    return jsonify({
        'count': 0,
        'unread': 0,
        'success': True
    })

@api_bp.route('/notifications', methods=['GET'])
@login_required
def notifications_list():
    """API pour lister les notifications"""
    return jsonify({
        'notifications': [],
        'count': 0,
        'success': True
    })

# Routes API pour la gestion des produits
@api_bp.route('/seller/products', methods=['POST'])
@login_required
def add_product_api():
    """API pour ajouter un produit"""
    if current_user.role != 'vendeur':
        return jsonify({'success': False, 'message': 'Accès non autorisé'}), 403
    
    try:
        # Récupérer les données du formulaire ou JSON
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form.to_dict()
        
        # Validation des champs requis
        required_fields = ['nom', 'categorie', 'prix_unitaire', 'quantite_stock']
        missing_fields = []
        
        for field in required_fields:
            if field not in data or not data[field]:
                missing_fields.append(field)
        
        if missing_fields:
            return jsonify({
                'success': False,
                'message': f'Champs manquants : {", ".join(missing_fields)}'
            }), 400
        
        # Créer le nouveau produit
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
            'product_id': product.id,
            'redirect': '/seller/products'
        })
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'message': f'Erreur de validation : {str(e)}'
        }), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erreur serveur : {str(e)}'
        }), 500