# 🛒 Smart Sales - Système de Gestion des Ventes

## 📋 Description

Smart Sales est une application web complète de gestion des ventes développée avec Flask. Elle permet aux vendeurs de gérer leurs produits et stocks, et aux acheteurs d'effectuer des achats en ligne. Le système inclut un tableau de bord interactif avec des analyses prédictives.

## ✨ Fonctionnalités

### 👤 Authentification
- Connexion séparée pour vendeurs, acheteurs et administrateurs
- Inscription sécurisée avec validation
- Gestion des sessions utilisateur

### 👨‍💼 Interface Vendeur
- **Gestion des produits** : Ajouter, modifier, supprimer des produits
- **Suivi des stocks** : Alertes de stock faible, gestion des ruptures
- **Historique des ventes** : Consultation des ventes passées
- **Tableau de bord** : KPIs et statistiques en temps réel
- **Génération de factures PDF**

### 🛍️ Interface Acheteur
- **Catalogue produits** : Navigation par catégories
- **Système d'achat** : Panier et processus de commande
- **Historique d'achats** : Consultation des achats précédents

### 📊 Tableau de Bord Analytique (Dash)
- **Visualisations interactives** : Graphiques des ventes, tendances
- **Prédictions** : Algorithmes ML pour prévoir les ventes
- **Analyses par catégorie** : Performance des différents produits
- **KPIs en temps réel** : Chiffre d'affaires, panier moyen, etc.

### 🔧 Interface Admin
- **Gestion des utilisateurs** : Création et administration des comptes
- **Rapports globaux** : Vue d'ensemble du système
- **Configuration** : Paramètres de l'application

## 🛠️ Technologies Utilisées

### Backend
- **Flask 3.0.0** : Framework web principal
- **SQLAlchemy 2.0.23** : ORM pour la base de données
- **Flask-Login 0.6.3** : Gestion de l'authentification
- **Flask-WTF 1.2.1** : Formulaires et validation
- **Werkzeug 3.0.1** : Utilitaires WSGI et sécurité

### Base de Données
- **SQLite** : Base de données intégrée pour le développement
- **Flask-SQLAlchemy 3.1.1** : Extension Flask pour SQLAlchemy

### Frontend & Visualisation
- **Dash 2.14.2** : Tableau de bord interactif
- **dash-bootstrap-components 1.5.0** : Composants Bootstrap pour Dash
- **Plotly 5.18.0** : Graphiques et visualisations interactives
- **Bootstrap 5.1.3** : Framework CSS responsive
- **JavaScript (ES6+)** : Interactions côté client, panier d'achat, AJAX
- **Font Awesome 6.0** : Icônes vectorielles
- **Google Fonts (Inter)** : Typographie moderne
- **CSS3** : Styles personnalisés et animations

### Analyse de Données & ML
- **pandas 2.1.4** : Manipulation des données
- **scikit-learn 1.3.2** : Algorithmes de machine learning
- **numpy 1.26.2** : Calculs numériques
- **scipy 1.11.4** : Calculs scientifiques avancés

### Génération de Documents
- **ReportLab 4.0.8** : Génération de factures PDF
- **Pillow 10.1.0** : Traitement d'images pour PDF
- **openpyxl 3.1.2** : Export Excel

### Sécurité & Validation
- **email-validator 2.1.0** : Validation des adresses e-mail
- **python-dotenv 1.0.0** : Gestion des variables d'environnement

### Utilitaires & Support
- **python-dateutil 2.8.2** : Manipulation avancée des dates
- **pytz 2023.3** : Gestion des fuseaux horaires

### Serveur de Production
- **Gunicorn 21.2.0** : Serveur WSGI pour la production

### Tests (Optionnel)
- **pytest 7.4.3** : Framework de tests
- **pytest-flask 1.3.0** : Tests spécifiques à Flask

## 📦 Installation

### Prérequis
- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)

### Étapes d'installation

1. **Cloner le projet**
```bash
git clone <url-du-projet>
cd smart_sales2
```

2. **Créer un environnement virtuel**
```bash
python -m venv venv
```

3. **Activer l'environnement virtuel**

Windows :
```bash
venv\Scripts\activate
```

Linux/Mac :
```bash
source venv/bin/activate
```

4. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

5. **Configurer la base de données**
La base de données SQLite sera créée automatiquement au premier lancement.

6. **Lancer l'application**
```bash
python app.py
```

L'application sera accessible sur `http://127.0.0.1:5000`

## 👥 Comptes de Test

### Administrateur
- **Nom d'utilisateur** : admin
- **Mot de passe** : admin123

### Vendeur de Test
- **Nom d'utilisateur** : vendeur1
- **Mot de passe** : vente123

### Acheteur de Test
- **Nom d'utilisateur** : acheteur1
- **Mot de passe** : achat123

## 📁 Structure du Projet

```
smart_sales2/
├── app.py                  # Application principale
├── database.py            # Configuration base de données
├── requirements.txt        # Dépendances Python
├── create_db.py           # Script de création DB avec données test
│
├── models/                # Modèles de données
│   ├── user.py           # Modèle Utilisateur et Achat
│   └── product.py        # Modèle Produit
│
├── routes/               # Routes de l'application
│   ├── auth.py          # Authentification
│   ├── main.py          # Routes principales
│   ├── seller.py        # Interface vendeur
│   ├── buyer.py         # Interface acheteur
│   └── api.py           # API REST
│
├── forms/               # Formulaires WTF
│   ├── auth_forms.py    # Formulaires d'authentification
│   └── product_forms.py # Formulaires produits
│
├── templates/           # Templates HTML
│   ├── base.html        # Template de base
│   ├── index.html       # Page d'accueil
│   ├── auth/           # Templates d'authentification
│   ├── seller/         # Templates vendeur
│   ├── buyer/          # Templates acheteur
│   ├── admin/          # Templates admin
│   └── errors/         # Pages d'erreur
│
├── static/             # Fichiers statiques
│   ├── css/           # Styles CSS personnalisés
│   │   └── style.css  # Feuille de style principale
│   ├── js/            # Scripts JavaScript
│   │   ├── main.js    # Fonctions utilitaires globales
│   │   └── purchase.js # Gestion du panier d'achat
│   ├── images/        # Images et ressources visuelles
│   └── invoices/      # Répertoire des factures générées
│
├── dashboard/          # Application Dash
│   ├── app_dash.py     # Configuration Dash
│   ├── callbacks.py    # Callbacks interactifs
│   └── components/     # Composants du dashboard
│
├── utils/              # Utilitaires
│   ├── csv_handler.py  # Gestion fichiers CSV
│   ├── pdf_generator.py # Génération PDF
│   └── data_analysis.py # Analyses et prédictions
│
├── uploads/            # Fichiers uploadés
│   └── invoices/       # Factures PDF
│
└── instance/           # Base de données
    └── database.db     # Base SQLite
```

## 💰 Devise

L'application utilise le **Franc CFA (FCFA)** comme devise principale. Tous les prix et montants sont affichés en FCFA.

## 🔧 Configuration

### Variables d'environnement
- `SECRET_KEY` : Clé secrète Flask (optionnel, valeur par défaut fournie)

### Catégories de produits
- Electronic accessories
- Fashion accessories  
- Food and beverages
- Health and beauty
- Home and lifestyle
- Sports and travel

## 📊 Fonctionnalités du Dashboard

### KPIs Disponibles
- Chiffre d'affaires total
- Nombre de ventes
- Panier moyen
- Produits en rupture
- Stock faible

### Visualisations
- **Graphiques interactifs** : Ventes par période avec Plotly
- **Analyse catégorielle** : Performance des différentes catégories de produits
- **Machine Learning** : Prédictions de ventes avec scikit-learn
- **Visualisations avancées** : Heatmaps, graphiques en barres, courbes de tendance
- **Filtrage dynamique** : Sélection de périodes et catégories
- **Export de données** : Téléchargement des rapports au format Excel/CSV

## 🔒 Sécurité

- **Authentification** : Mots de passe hashés avec Werkzeug
- **Protection CSRF** : Flask-WTF pour la protection contre les attaques CSRF
- **Gestion des sessions** : Flask-Login pour les sessions sécurisées
- **Validation** : Validation des formulaires côté serveur et client
- **Validation d'email** : Vérification du format des adresses e-mail
- **Variables d'environnement** : Configuration sécurisée avec python-dotenv

## 🐛 Développement et Debug

### Mode Debug
L'application se lance en mode debug par défaut pour le développement.

### Tests
```bash
python -m pytest  # Si des tests sont ajoutés
```

### Base de données
Pour recréer la base de données avec des données de test :
```bash
python create_db.py
```

## 📈 Améliorations Futures

- [ ] **Notifications temps réel** : WebSockets pour les notifications instantanées
- [ ] **Export avancé** : Export des données en multiple formats (Excel, CSV, JSON)
- [ ] **Multi-devises** : Support de plusieurs devises avec taux de change
- [ ] **PWA** : Application web progressive pour mobile
- [ ] **API REST étendue** : API complète avec documentation Swagger
- [ ] **IA avancée** : Système de recommandations basé sur l'IA
- [ ] **Paiements** : Intégration de systèmes de paiement en ligne
- [ ] **Monitoring** : Tableau de bord de monitoring et logs avancés
- [ ] **Tests automatisés** : Suite de tests complète avec CI/CD
- [ ] **Internationalisation** : Support multilingue (i18n)

## 🤝 Contribution

1. Fork le projet
2. Créer une branche feature (`git checkout -b feature/nouvelle-fonctionnalite`)
3. Commit les changements (`git commit -am 'Ajout nouvelle fonctionnalité'`)
4. Push vers la branche (`git push origin feature/nouvelle-fonctionnalite`)
5. Créer une Pull Request

## 📄 Licence

Ce projet est développé dans le cadre d'un projet de fin d'année.

## 📞 Support

Pour toute question ou problème :
- Créer une issue sur le repository
- Consulter la documentation dans le code

---

**Smart Sales v16** - Système de gestion des ventes moderne et intuitif 🚀