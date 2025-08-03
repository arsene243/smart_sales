from flask import Flask, render_template, redirect, url_for, flash
from flask_login import LoginManager, login_required, current_user
from database import db
from models.user import User
import os

def create_app():
    """Créer et configurer l'application Flask"""
    app = Flask(__name__)
    
    # Configuration de base
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or 'dev-secret-key-please-change-in-production'
    app.config['WTF_CSRF_ENABLED'] = False  # Désactiver CSRF pour simplifier les tests
    
    # Créer le dossier instance avec le chemin absolu
    basedir = os.path.abspath(os.path.dirname(__file__))
    instance_path = os.path.join(basedir, 'instance')
    
    # S'assurer que le dossier instance existe
    try:
        if not os.path.exists(instance_path):
            os.makedirs(instance_path)
            print(f"✓ Dossier instance créé : {instance_path}")
    except Exception as e:
        print(f"❌ Erreur création dossier instance : {e}")
    
    # Configuration de la base de données avec chemin absolu
    db_file = os.path.join(instance_path, 'database.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_file}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Autres configurations
    app.config['UPLOAD_FOLDER'] = 'uploads'
    app.config['INVOICE_FOLDER'] = os.path.join('uploads', 'invoices')
    app.config['SALES_DATA_FILE'] = 'ventes.csv'
    
    # Catégories de produits
    app.config['PRODUCT_CATEGORIES'] = [
        'Electronic accessories',
        'Fashion accessories',
        'Food and beverages',
        'Health and beauty',
        'Home and lifestyle',
        'Sports and travel'
    ]
    
    # Créer les dossiers nécessaires
    try:
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        os.makedirs(app.config['INVOICE_FOLDER'], exist_ok=True)
    except Exception as e:
        print(f"Erreur création dossiers : {e}")
    
    # Initialiser les extensions
    db.init_app(app)
    
    # Configuration de Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Veuillez vous connecter pour accéder à cette page.'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Créer les tables de la base de données
    with app.app_context():
        try:
            db.create_all()
            print("Tables de base de donnees creees")
            
            # Créer un utilisateur admin par défaut si aucun n'existe
            from models.user import User
            from werkzeug.security import generate_password_hash
            
            if not User.query.filter_by(role='admin').first():
                admin = User(
                    username='admin',
                    email='admin@smartsales.com',
                    role='admin'
                )
                admin.password_hash = generate_password_hash('admin123')
                db.session.add(admin)
                db.session.commit()
                print("Utilisateur admin cree : admin / admin123")
        except Exception as e:
            print(f"Erreur base de donnees : {e}")
            print("Essayez : python create_db.py")
    
    # Enregistrer les blueprints
    from routes.main import main_bp
    from routes.auth import auth_bp
    from routes.seller import seller_bp
    from routes.buyer import buyer_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(seller_bp, url_prefix='/seller')
    app.register_blueprint(buyer_bp, url_prefix='/buyer')
    
    # VERSION 16: Enregistrer l'API si disponible
    try:
        from routes.api import api_bp
        app.register_blueprint(api_bp)
        print("API activee")
    except ImportError:
        print("Module API non trouve - creez routes/api.py")
    
    # Route principale
    @app.route('/')
    def index():
        """Page d'accueil avec redirection selon le rôle"""
        if current_user.is_authenticated:
            if current_user.role == 'vendeur':
                return redirect(url_for('seller.dashboard'))
            elif current_user.role == 'acheteur':
                return redirect(url_for('buyer.purchase'))
            elif current_user.role == 'admin':
                return redirect(url_for('main.admin_dashboard'))
        return render_template('index.html')
    
    # Gestion des erreurs
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('errors/500.html'), 500
    
    @app.errorhandler(403)
    def forbidden_error(error):
        return render_template('errors/403.html'), 403
    
    # Context processors
    @app.context_processor
    def inject_user():
        return dict(current_user=current_user)
    
    @app.context_processor
    def inject_config():
        return dict(
            CURRENCY='FCFA',
            CURRENCY_SYMBOL='FCFA'
        )
    
    # Filtres Jinja2 personnalisés
    @app.template_filter('currency')
    def currency_filter(value):
        """Formater les montants en FCFA"""
        try:
            return f"{int(value):,} FCFA".replace(',', ' ')
        except:
            return "0 FCFA"
    
    @app.template_filter('datetime')
    def datetime_filter(value):
        """Formater les dates"""
        if value:
            return value.strftime('%d/%m/%Y %H:%M')
        return ''
    
    # Initialiser Dash pour le tableau de bord (optionnel)
    try:
        from dashboard.app_dash import init_dash
        init_dash(app)
        print("Dashboard Dash initialise")
    except ImportError:
        try:
            from dashboard.app_dash import create_dash_app
            create_dash_app(app)
            print("Dashboard Dash initialise (methode alternative)")
        except:
            pass  # Dashboard optionnel
    except Exception as e:
        pass  # Dashboard optionnel
    
    return app

# Créer l'application
app = create_app()

if __name__ == '__main__':
    # Afficher les informations de démarrage
    print("\n" + "="*50)
    print("SMART SALES 2025 - VERSION 16")
    print("="*50)
    print("\nURL : http://127.0.0.1:5000")
    print("\nComptes de test :")
    print("   Admin    : admin / admin123")
    print("   Vendeur  : vendeur1 / vente123") 
    print("   Acheteur : acheteur1 / achat123")
    print("\nNouveautes v16 :")
    print("   - API pour l'ajout de produits")
    print("   - Correction des erreurs 404 notifications")
    print("   - Support AJAX pour les formulaires")
    print("\n" + "="*50 + "\n")
    
    # Mode debug pour le développement
    app.run(debug=True, host='127.0.0.1', port=5000)