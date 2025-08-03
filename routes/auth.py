from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash
from urllib.parse import urlparse
from forms.auth_forms import LoginForm, RegisterForm, LoginSellerForm, LoginBuyerForm

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Page de connexion principale"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    return render_template('auth/login_choice.html')

@auth_bp.route('/login/buyer', methods=['GET', 'POST'])
def login_buyer():
    """Connexion pour les acheteurs"""
    if current_user.is_authenticated:
        return redirect(url_for('buyer.purchase'))
    
    form = LoginBuyerForm()
    
    # Pré-remplir le nom d'utilisateur si fourni en paramètre
    if request.method == 'GET' and 'username' in request.args:
        form.username.data = request.args.get('username')
    
    if form.validate_on_submit():
        # Import local pour éviter l'import circulaire
        from database import db
        from models.user import User
        
        user = User.query.filter_by(
            username=form.username.data,
            role='acheteur'
        ).first()
        
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            if not next_page or urlparse(next_page).netloc != '':
                next_page = url_for('buyer.purchase')
            return redirect(next_page)
        else:
            flash('Nom d\'utilisateur ou mot de passe incorrect.', 'danger')
    
    return render_template('auth/login_buyer.html', form=form)

@auth_bp.route('/login/seller', methods=['GET', 'POST'])
def login_seller():
    """Connexion pour les vendeurs"""
    if current_user.is_authenticated:
        return redirect(url_for('seller.dashboard'))
    
    form = LoginSellerForm()
    
    if form.validate_on_submit():
        # Import local pour éviter l'import circulaire
        from database import db
        from models.user import User
        
        user = User.query.filter_by(
            username=form.username.data,
            role='vendeur'
        ).first()
        
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            if not next_page or urlparse(next_page).netloc != '':
                next_page = url_for('seller.dashboard')
            return redirect(next_page)
        else:
            flash('Nom d\'utilisateur ou mot de passe incorrect.', 'danger')
    
    return render_template('auth/login_seller.html', form=form)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Inscription d'un nouvel utilisateur"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = RegisterForm()
    
    # Debug des erreurs de formulaire
    if request.method == 'POST':
        print(f"=== DEBUG INSCRIPTION ===")
        print(f"Formulaire soumis: {form.data}")
        print(f"Formulaire valide: {form.validate()}")
        if form.errors:
            print(f"Erreurs formulaire: {form.errors}")
    
    if form.validate_on_submit():
        # Import local pour éviter l'import circulaire
        from database import db
        from models.user import User
        
        # Vérifier si l'utilisateur existe déjà
        if User.query.filter_by(username=form.username.data).first():
            flash('Ce nom d\'utilisateur est déjà pris.', 'danger')
            return render_template('auth/register.html', form=form)
        
        if User.query.filter_by(email=form.email.data).first():
            flash('Cette adresse email est déjà utilisée.', 'danger')
            return render_template('auth/register.html', form=form)
        
        # Créer le nouvel utilisateur (toujours acheteur)
        user = User(
            username=form.username.data,
            email=form.email.data,
            role='acheteur',  # Forcé à acheteur
            nom_complet=form.nom_complet.data,
            telephone=form.telephone.data
        )
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        
        flash(f'Félicitations {form.username.data}! Votre compte acheteur a été créé avec succès. Connectez-vous maintenant avec vos identifiants.', 'success')
        
        # Rediriger vers la page de connexion acheteur avec le nom d'utilisateur
        return redirect(url_for('auth.login_buyer', username=form.username.data))
    
    return render_template('auth/register.html', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    """Déconnexion"""
    logout_user()
    flash('Vous avez été déconnecté avec succès.', 'success')
    return redirect(url_for('index'))