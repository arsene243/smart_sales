from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SelectField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError

class LoginForm(FlaskForm):
    """Formulaire de connexion générique"""
    username = StringField('Nom d\'utilisateur', validators=[DataRequired()])
    password = PasswordField('Mot de passe', validators=[DataRequired()])
    remember = BooleanField('Se souvenir de moi')
    submit = SubmitField('Se connecter')

class LoginSellerForm(FlaskForm):
    """Formulaire de connexion vendeur"""
    username = StringField('Nom d\'utilisateur', validators=[DataRequired()])
    password = PasswordField('Mot de passe', validators=[DataRequired()])
    remember = BooleanField('Se souvenir de moi')
    submit = SubmitField('Se connecter')

class LoginBuyerForm(FlaskForm):
    """Formulaire de connexion acheteur"""
    username = StringField('Nom d\'utilisateur', validators=[DataRequired()])
    password = PasswordField('Mot de passe', validators=[DataRequired()])
    remember = BooleanField('Se souvenir de moi')
    submit = SubmitField('Se connecter')

class RegisterForm(FlaskForm):
    """Formulaire d'inscription"""
    username = StringField('Nom d\'utilisateur', validators=[
        DataRequired(),
        Length(min=3, max=20, message='Le nom d\'utilisateur doit contenir entre 3 et 20 caractères')
    ])
    email = StringField('Email', validators=[
        DataRequired(),
        Email(message='Email invalide')
    ])
    password = PasswordField('Mot de passe', validators=[
        DataRequired(),
        Length(min=6, message='Le mot de passe doit contenir au moins 6 caractères')
    ])
    confirm_password = PasswordField('Confirmer le mot de passe', validators=[
        DataRequired(),
        EqualTo('password', message='Les mots de passe ne correspondent pas')
    ])
    role = SelectField('Type de compte', choices=[
        ('acheteur', 'Acheteur'),
        ('vendeur', 'Vendeur')
    ], default='acheteur')  # Valeur par défaut, plus de validation requise
    nom_complet = StringField('Nom complet', validators=[DataRequired()])
    telephone = StringField('Téléphone', validators=[Length(max=20)])
    submit = SubmitField('S\'inscrire')