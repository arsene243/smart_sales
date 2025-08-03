from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, IntegerField, SelectField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Optional

class ProductForm(FlaskForm):
    """Formulaire pour ajouter/modifier un produit"""
    nom = StringField('Nom du produit', validators=[DataRequired()])
    categorie = SelectField('Catégorie', validators=[DataRequired()])
    prix_unitaire = FloatField('Prix unitaire (FCFA)', validators=[
        DataRequired(),
        NumberRange(min=0, message='Le prix doit être positif')
    ])
    quantite_stock = IntegerField('Quantité en stock', validators=[
        DataRequired(),
        NumberRange(min=0, message='La quantité doit être positive')
    ])
    unite_mesure = SelectField('Unité de mesure', choices=[
        ('unité', 'Unité'),
        ('kg', 'Kilogramme'),
        ('litre', 'Litre'),
        ('paquet', 'Paquet'),
        ('boîte', 'Boîte'),
        ('pièce', 'Pièce')
    ], default='unité')
    seuil_alerte = IntegerField('Seuil d\'alerte', validators=[
        Optional(),
        NumberRange(min=0)
    ], default=10)
    description = TextAreaField('Description', validators=[Optional()])
    submit = SubmitField('Enregistrer')