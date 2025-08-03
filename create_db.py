import os
import sys
from datetime import datetime

def create_database_and_users():
    """Créer la base de données et les utilisateurs de test"""
    
    print("=== CRÉATION DE LA BASE DE DONNÉES ===\n")
    
    # 1. S'assurer que le dossier instance existe
    instance_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance')
    if not os.path.exists(instance_dir):
        os.makedirs(instance_dir)
        print(f"✓ Dossier instance créé : {instance_dir}")
    
    # 2. Supprimer l'ancienne base de données si elle existe
    db_file = os.path.join(instance_dir, 'database.db')
    if os.path.exists(db_file):
        try:
            os.remove(db_file)
            print("✓ Ancienne base de données supprimée")
        except:
            print("⚠️ Impossible de supprimer l'ancienne base de données")
            print("  Fermez toutes les applications qui l'utilisent et réessayez")
            return False
    
    # 3. Importer Flask et créer l'app
    try:
        from flask import Flask
        from flask_sqlalchemy import SQLAlchemy
        from werkzeug.security import generate_password_hash
        
        # Créer une app Flask minimale
        app = Flask(__name__)
        app.config['SECRET_KEY'] = 'dev-key-2025'
        app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_file}'
        app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        
        # Initialiser SQLAlchemy
        db = SQLAlchemy(app)
        
        print("\n✓ Application Flask créée")
        
    except ImportError as e:
        print(f"✗ Erreur d'import : {e}")
        print("  Vérifiez que Flask et Flask-SQLAlchemy sont installés")
        return False
    
    # 4. Définir le modèle User directement ici
    class User(db.Model):
        __tablename__ = 'users'
        
        id = db.Column(db.Integer, primary_key=True)
        username = db.Column(db.String(80), unique=True, nullable=False)
        email = db.Column(db.String(120), unique=True, nullable=False)
        password_hash = db.Column(db.String(200), nullable=False)
        role = db.Column(db.String(20), nullable=False)
        nom_complet = db.Column(db.String(100))
        telephone = db.Column(db.String(20))
        adresse = db.Column(db.Text)
        date_creation = db.Column(db.DateTime, default=datetime.utcnow)
        derniere_connexion = db.Column(db.DateTime)
        is_active = db.Column(db.Boolean, default=True)
        
        def set_password(self, password):
            self.password_hash = generate_password_hash(password)
    
    # 5. Définir le modèle Product
    class Product(db.Model):
        __tablename__ = 'products'
        
        id = db.Column(db.Integer, primary_key=True)
        nom = db.Column(db.String(100), nullable=False)
        categorie = db.Column(db.String(50), nullable=False)
        prix_unitaire = db.Column(db.Float, nullable=False)
        quantite_stock = db.Column(db.Integer, default=0)
        unite_mesure = db.Column(db.String(20), default='unité')
        seuil_alerte = db.Column(db.Integer, default=10)
        description = db.Column(db.Text)
        date_ajout = db.Column(db.DateTime, default=datetime.utcnow)
        derniere_modification = db.Column(db.DateTime)
    
    # 6. Définir le modèle Purchase
    class Purchase(db.Model):
        __tablename__ = 'purchases'
        
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
        product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
        quantite = db.Column(db.Integer, nullable=False)
        prix_unitaire = db.Column(db.Float, nullable=False)
        prix_total = db.Column(db.Float, nullable=False)
        date_achat = db.Column(db.DateTime, default=datetime.utcnow)
        statut = db.Column(db.String(20), default='completed')
    
    # 7. Créer les tables
    with app.app_context():
        try:
            db.create_all()
            print("✓ Tables créées avec succès")
            
            # 8. Créer les utilisateurs de test
            users_data = [
                {
                    'username': 'admin',
                    'email': 'admin@smartsales.com',
                    'password': 'admin123',
                    'role': 'admin',
                    'nom_complet': 'Administrateur'
                },
                {
                    'username': 'vendeur1',
                    'email': 'vendeur1@smartsales.com',
                    'password': 'vente123',
                    'role': 'vendeur',
                    'nom_complet': 'Jean Vendeur'
                },
                {
                    'username': 'vendeur2',
                    'email': 'vendeur2@smartsales.com',
                    'password': 'vente456',
                    'role': 'vendeur',
                    'nom_complet': 'Marie Commerce'
                },
                {
                    'username': 'acheteur1',
                    'email': 'acheteur1@smartsales.com',
                    'password': 'achat123',
                    'role': 'acheteur',
                    'nom_complet': 'Paul Client'
                },
                {
                    'username': 'acheteur2',
                    'email': 'acheteur2@smartsales.com',
                    'password': 'achat456',
                    'role': 'acheteur',
                    'nom_complet': 'Sophie Acheteuse'
                }
            ]
            
            print("\nCréation des utilisateurs...")
            for user_data in users_data:
                # Vérifier si l'utilisateur existe déjà
                existing = User.query.filter_by(username=user_data['username']).first()
                if not existing:
                    user = User(
                        username=user_data['username'],
                        email=user_data['email'],
                        role=user_data['role'],
                        nom_complet=user_data['nom_complet']
                    )
                    user.set_password(user_data['password'])
                    db.session.add(user)
                    print(f"  ✓ {user_data['username']} / {user_data['password']}")
                else:
                    print(f"  - {user_data['username']} existe déjà")
            
            db.session.commit()
            
            # 9. Créer quelques produits de test
            products_data = [
                {
                    'nom': 'Shampooing Dove',
                    'categorie': 'Health and beauty',
                    'prix_unitaire': 3500,
                    'quantite_stock': 50,
                    'description': 'Shampooing doux pour tous types de cheveux'
                },
                {
                    'nom': 'Savon de Marseille',
                    'categorie': 'Health and beauty',
                    'prix_unitaire': 500,
                    'quantite_stock': 100,
                    'description': 'Savon naturel 100g'
                },
                {
                    'nom': 'Chargeur USB-C',
                    'categorie': 'Electronic accessories',
                    'prix_unitaire': 5000,
                    'quantite_stock': 30,
                    'description': 'Chargeur rapide 20W'
                },
                {
                    'nom': 'Eau minérale 1.5L',
                    'categorie': 'Food and beverages',
                    'prix_unitaire': 500,
                    'quantite_stock': 200,
                    'description': 'Eau minérale naturelle'
                }
            ]
            
            print("\nCréation des produits...")
            for product_data in products_data:
                existing = Product.query.filter_by(nom=product_data['nom']).first()
                if not existing:
                    product = Product(**product_data)
                    db.session.add(product)
                    print(f"  ✓ {product_data['nom']} - {product_data['prix_unitaire']} FCFA")
            
            db.session.commit()
            
            # 10. Vérifier la création
            print("\n✅ BASE DE DONNÉES CRÉÉE AVEC SUCCÈS!")
            print(f"\nFichier : {db_file}")
            print(f"Taille : {os.path.getsize(db_file) / 1024:.1f} KB")
            
            # Afficher le résumé
            user_count = User.query.count()
            product_count = Product.query.count()
            
            print(f"\nRésumé :")
            print(f"  - {user_count} utilisateurs")
            print(f"  - {product_count} produits")
            
            print("\n📋 COMPTES DISPONIBLES :")
            print("  Admin    : admin / admin123")
            print("  Vendeur  : vendeur1 / vente123")
            print("  Acheteur : acheteur1 / achat123")
            
            return True
            
        except Exception as e:
            print(f"\n✗ Erreur lors de la création : {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == '__main__':
    success = create_database_and_users()
    
    if success:
        print("\n✅ Tout est prêt!")
        print("Vous pouvez maintenant lancer : python app.py")
    else:
        print("\n❌ Des erreurs se sont produites")
        print("Vérifiez les messages d'erreur ci-dessus")