from database import db
from datetime import datetime

class Product(db.Model):
    """Modèle pour les produits"""
    __tablename__ = 'products'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    categorie = db.Column(db.String(50), nullable=False)
    prix_unitaire = db.Column(db.Float, nullable=False)
    quantite_stock = db.Column(db.Integer, default=0)
    seuil_alerte = db.Column(db.Integer, default=10)
    description = db.Column(db.Text)
    unite_mesure = db.Column(db.String(20), default='unité')
    
    # Colonnes supplémentaires pour la gestion
    is_active = db.Column(db.Boolean, default=True)
    en_rupture = db.Column(db.Boolean, default=False)
    
    # Dates
    date_ajout = db.Column(db.DateTime, default=datetime.utcnow)
    date_modification = db.Column(db.DateTime, onupdate=datetime.utcnow)
    
    # Statistiques
    total_vendu = db.Column(db.Integer, default=0)
    revenus_generes = db.Column(db.Float, default=0.0)
    
    # Relations (sera utilisé plus tard)
    # purchases = db.relationship('Purchase', backref='product', lazy='dynamic')
    
    def __repr__(self):
        return f'<Product {self.nom}>'
    
    def update_stock(self, quantity_sold):
        """Mettre à jour le stock après une vente"""
        self.quantite_stock -= quantity_sold
        self.total_vendu += quantity_sold
        self.revenus_generes += quantity_sold * self.prix_unitaire
        
        # Vérifier si en rupture
        if self.quantite_stock <= 0:
            self.en_rupture = True
            self.quantite_stock = 0
        else:
            self.en_rupture = False
    
    def is_low_stock(self):
        """Vérifier si le stock est bas"""
        return self.quantite_stock <= self.seuil_alerte
    
    def get_formatted_price(self):
        """Retourner le prix formaté en FCFA"""
        return f"{int(self.prix_unitaire):,} FCFA".replace(',', ' ')
    
    def get_stock_color(self):
        """Retourner la couleur selon le niveau de stock"""
        if self.en_rupture:
            return 'danger'
        elif self.is_low_stock():
            return 'warning'
        else:
            return 'success'
    
    def get_stock_status(self):
        """Retourner le statut du stock"""
        if self.en_rupture:
            return 'Rupture'
        elif self.is_low_stock():
            return 'Stock faible'
        else:
            return 'En stock'
    
    def calculate_value(self):
        """Calculer la valeur totale du stock"""
        return self.quantite_stock * self.prix_unitaire
    
    def to_dict(self):
        """Convertir en dictionnaire pour l'API"""
        return {
            'id': self.id,
            'nom': self.nom,
            'categorie': self.categorie,
            'prix_unitaire': self.prix_unitaire,
            'quantite_stock': self.quantite_stock,
            'unite_mesure': self.unite_mesure,
            'en_rupture': self.en_rupture,
            'is_low_stock': self.is_low_stock()
        }