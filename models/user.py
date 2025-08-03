from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from database import db

class User(UserMixin, db.Model):
    """Modèle pour les utilisateurs (acheteurs et vendeurs)"""
    __tablename__ = 'users'
    
    # Colonnes principales
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='acheteur')  # 'acheteur' ou 'vendeur'
    
    # Informations additionnelles
    nom_complet = db.Column(db.String(100))
    telephone = db.Column(db.String(20))
    adresse = db.Column(db.String(200))
    
    # Timestamps
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    derniere_connexion = db.Column(db.DateTime)
    
    # Statut du compte
    is_active = db.Column(db.Boolean, default=True)
    
    # Relations
    achats = db.relationship('Purchase', backref='acheteur', lazy='dynamic', 
                           foreign_keys='Purchase.acheteur_id')
    ventes = db.relationship('Purchase', backref='vendeur', lazy='dynamic',
                           foreign_keys='Purchase.vendeur_id')
    
    def __init__(self, username, email, password_hash=None, role='acheteur', **kwargs):
        """Initialisation d'un utilisateur"""
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.role = role
        
        # Attributs optionnels
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
    
    def set_password(self, password):
        """Stocker le mot de passe en clair (pour simplifier les tests)"""
        self.password_hash = password
    
    def check_password(self, password):
        """Vérifier si le mot de passe est correct"""
        return self.password_hash == password
    
    def update_last_login(self):
        """Mettre à jour la dernière connexion"""
        self.derniere_connexion = datetime.utcnow()
        db.session.commit()
    
    def get_total_achats(self):
        """Obtenir le montant total des achats pour un acheteur"""
        if self.role != 'acheteur':
            return 0
        return sum(achat.montant_total for achat in self.achats)
    
    def get_total_ventes(self):
        """Obtenir le montant total des ventes pour un vendeur"""
        if self.role != 'vendeur':
            return 0
        return sum(vente.montant_total for vente in self.ventes)
    
    def get_nombre_transactions(self):
        """Obtenir le nombre de transactions"""
        if self.role == 'acheteur':
            return self.achats.count()
        elif self.role == 'vendeur':
            return self.ventes.count()
        return 0
    
    def to_dict(self):
        """Convertir l'objet en dictionnaire"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'nom_complet': self.nom_complet,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'is_active': self.is_active
        }
    
    def __repr__(self):
        return f'<User {self.username} ({self.role})>'


class Purchase(db.Model):
    """Modèle pour enregistrer les achats/ventes"""
    __tablename__ = 'purchases'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Relations avec les utilisateurs
    acheteur_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    vendeur_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Détails de la transaction
    date_achat = db.Column(db.DateTime, default=datetime.utcnow)
    montant_total = db.Column(db.Float, nullable=False)
    
    # Référence à la facture PDF
    numero_facture = db.Column(db.String(50), unique=True)
    chemin_facture = db.Column(db.String(200))
    
    # Détails des produits (stockés en JSON)
    details_produits = db.Column(db.JSON)
    
    # Statut
    statut = db.Column(db.String(20), default='complete')  # 'complete', 'annule', 'en_attente'
    
    def __init__(self, acheteur_id, vendeur_id, montant_total, details_produits=None):
        self.acheteur_id = acheteur_id
        self.vendeur_id = vendeur_id
        self.montant_total = montant_total
        self.details_produits = details_produits or []
        self.numero_facture = self.generate_invoice_number()
    
    def generate_invoice_number(self):
        """Générer un numéro de facture unique"""
        timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S%f')  # Inclure microsecondes
        return f"FAC-{timestamp}-{self.acheteur_id}"
    
    def to_dict(self):
        """Convertir en dictionnaire pour l'API"""
        return {
            'id': self.id,
            'acheteur': self.acheteur.username if self.acheteur else None,
            'vendeur': self.vendeur.username if self.vendeur else None,
            'date_achat': self.date_achat.isoformat() if self.date_achat else None,
            'montant_total': self.montant_total,
            'numero_facture': self.numero_facture,
            'details_produits': self.details_produits,
            'statut': self.statut
        }
    
    def __repr__(self):
        return f'<Purchase {self.numero_facture} - {self.montant_total} FCFA>'