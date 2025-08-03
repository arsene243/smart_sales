import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_squared_error
from datetime import datetime, timedelta
import warnings
# from config import Config
from utils.csv_handler import CSVHandler

warnings.filterwarnings('ignore')

class DataAnalyzer:
    """Classe pour l'analyse des données de ventes et les prédictions"""
    
    def __init__(self):
        self.csv_handler = CSVHandler()
        
    def load_sales_data(self):
        """Charger et préparer les données de ventes"""
        df = self.csv_handler.read_sales_data()
        
        if not df.empty:
            # Ajouter des colonnes temporelles utiles
            df['Mois'] = df['Date'].dt.month
            df['Année'] = df['Date'].dt.year
            df['Jour_semaine'] = df['Date'].dt.dayofweek
            df['Semaine'] = df['Date'].dt.isocalendar().week
            df['Trimestre'] = df['Date'].dt.quarter
            
        return df
    
    def get_kpis(self):
        """Calculer les KPIs principaux"""
        df = self.load_sales_data()
        
        if df.empty:
            return {
                'chiffre_affaires_total': 0,
                'nombre_ventes_total': 0,
                'panier_moyen': 0,
                'ventes_aujourd_hui': 0,
                'ca_aujourd_hui': 0,
                'ventes_ce_mois': 0,
                'ca_ce_mois': 0,
                'croissance_mensuelle': 0
            }
        
        # Date actuelle
        today = datetime.now().date()
        current_month = datetime.now().month
        current_year = datetime.now().year
        
        # Filtres temporels - derniers 7 jours pour avoir des données
        week_ago = today - timedelta(days=7)
        df_today = df[df['Date'].dt.date >= week_ago]  # Derniers 7 jours
        df_month = df[(df['Mois'] == current_month) & (df['Année'] == current_year)]
        
        # Mois précédent pour la croissance
        last_month = current_month - 1 if current_month > 1 else 12
        last_month_year = current_year if current_month > 1 else current_year - 1
        df_last_month = df[(df['Mois'] == last_month) & (df['Année'] == last_month_year)]
        
        # Calcul de la croissance
        ca_ce_mois = float(df_month['Prix total'].sum())
        ca_mois_dernier = float(df_last_month['Prix total'].sum())
        croissance = ((ca_ce_mois - ca_mois_dernier) / ca_mois_dernier * 100) if ca_mois_dernier > 0 else 0
        
        return {
            'chiffre_affaires_total': float(df['Prix total'].sum()),
            'nombre_ventes_total': len(df),
            'panier_moyen': float(df['Prix total'].mean()),
            'ventes_aujourd_hui': len(df_today),
            'ca_aujourd_hui': float(df_today['Prix total'].sum()),
            'ventes_ce_mois': len(df_month),
            'ca_ce_mois': ca_ce_mois,
            'croissance_mensuelle': round(croissance, 2)
        }
    
    def get_top_categories(self, limit=5):
        """Obtenir les catégories les plus vendues"""
        df = self.load_sales_data()
        
        if df.empty:
            return []
        
        # Grouper par catégorie
        category_sales = df.groupby('Catégorie produit').agg({
            'Prix total': 'sum',
            'Quantité': 'sum'
        }).round(2)
        
        # Trier par chiffre d'affaires
        category_sales = category_sales.sort_values('Prix total', ascending=False).head(limit)
        
        return [
            {
                'categorie': cat,
                'chiffre_affaires': float(row['Prix total']),
                'quantite': int(row['Quantité'])
            }
            for cat, row in category_sales.iterrows()
        ]
    
    def get_most_profitable_products(self, limit=10):
        """Obtenir les produits les plus rentables"""
        df = self.load_sales_data()
        
        if df.empty:
            return []
        
        # Grouper par produit
        product_profits = df.groupby('Produit').agg({
            'Prix total': 'sum',
            'Quantité': 'sum',
            'Prix unitaire': 'mean'
        }).round(2)
        
        # Calculer la marge (estimation simple)
        product_profits['Marge_estimee'] = product_profits['Prix total'] * 0.3  # 30% de marge estimée
        
        # Trier par profit total
        top_products = product_profits.sort_values('Prix total', ascending=False).head(limit)
        
        return [
            {
                'produit': prod,
                'chiffre_affaires': float(row['Prix total']),
                'quantite_vendue': int(row['Quantité']),
                'prix_moyen': float(row['Prix unitaire']),
                'marge_estimee': float(row['Marge_estimee'])
            }
            for prod, row in top_products.iterrows()
        ]
    
    def get_least_profitable_products(self, limit=10):
        """Obtenir les produits les moins performants"""
        df = self.load_sales_data()
        
        if df.empty:
            return []
        
        # Grouper par produit
        product_sales = df.groupby('Produit').agg({
            'Prix total': 'sum',
            'Quantité': 'sum'
        }).round(2)
        
        # Filtrer les produits avec peu de ventes
        low_performers = product_sales[product_sales['Quantité'] < product_sales['Quantité'].quantile(0.25)]
        low_performers = low_performers.sort_values('Prix total').head(limit)
        
        return [
            {
                'produit': prod,
                'chiffre_affaires': float(row['Prix total']),
                'quantite_vendue': int(row['Quantité'])
            }
            for prod, row in low_performers.iterrows()
        ]
    
    def get_monthly_sales_evolution(self):
        """Obtenir l'évolution mensuelle des ventes"""
        df = self.load_sales_data()
        
        if df.empty:
            return []
        
        # Grouper par année et mois
        monthly_sales = df.groupby([df['Date'].dt.year, df['Date'].dt.month]).agg({
            'Prix total': 'sum',
            'Quantité': 'sum'
        }).round(2)
        
        # Formater les résultats
        evolution = []
        for (year, month), row in monthly_sales.iterrows():
            evolution.append({
                'annee': int(year),
                'mois': int(month),
                'mois_nom': pd.Timestamp(year=year, month=month, day=1).strftime('%B %Y'),
                'chiffre_affaires': float(row['Prix total']),
                'quantite': int(row['Quantité'])
            })
        
        return evolution
    
    def get_sales_predictions(self, days_ahead=30):
        """Prédire les ventes futures par catégorie"""
        df = self.load_sales_data()
        
        if df.empty or len(df) < 30:  # Besoin d'au moins 30 jours de données
            return {'error': 'Données insuffisantes pour les prédictions'}
        
        predictions = {}
        
        # Pour chaque catégorie
        for category in df['Catégorie produit'].unique():
            cat_df = df[df['Catégorie produit'] == category].copy()
            
            if len(cat_df) < 10:  # Pas assez de données pour cette catégorie
                continue
            
            # Préparer les données pour la régression
            cat_df['Jour_numero'] = (cat_df['Date'] - cat_df['Date'].min()).dt.days
            
            # Agrégation par jour
            daily_sales = cat_df.groupby('Jour_numero')['Prix total'].sum().reset_index()
            
            if len(daily_sales) < 5:
                continue
            
            # Régression linéaire
            X = daily_sales[['Jour_numero']]
            y = daily_sales['Prix total']
            
            try:
                model = LinearRegression()
                model.fit(X, y)
                
                # Score du modèle
                r2 = r2_score(y, model.predict(X))
                
                # Prédictions futures
                last_day = X.max().values[0]
                future_days = np.array([[last_day + i] for i in range(1, days_ahead + 1)])
                future_predictions = model.predict(future_days)
                
                # Calculer la tendance
                tendance = 'croissante' if model.coef_[0] > 0 else 'décroissante'
                taux_croissance = (model.coef_[0] / y.mean() * 100) if y.mean() > 0 else 0
                
                predictions[category] = {
                    'tendance': tendance,
                    'taux_croissance_journalier': round(float(taux_croissance), 2),
                    'prediction_30j': round(float(future_predictions.sum()), 2),
                    'prediction_moyenne_jour': round(float(future_predictions.mean()), 2),
                    'fiabilite': round(float(r2 * 100), 2),
                    'coefficient': round(float(model.coef_[0]), 2)
                }
                
            except Exception as e:
                print(f"Erreur prédiction pour {category}: {str(e)}")
                continue
        
        return predictions
    
    def get_hourly_analysis(self):
        """Analyser les ventes par heure de la journée"""
        df = self.load_sales_data()
        
        if df.empty:
            return []
        
        # Ajouter l'heure
        df['Heure'] = df['Date'].dt.hour
        
        # Grouper par heure
        hourly_sales = df.groupby('Heure').agg({
            'Prix total': ['sum', 'mean', 'count']
        }).round(2)
        
        return [
            {
                'heure': int(hour),
                'total_ventes': float(row[('Prix total', 'sum')]),
                'moyenne_vente': float(row[('Prix total', 'mean')]),
                'nombre_ventes': int(row[('Prix total', 'count')])
            }
            for hour, row in hourly_sales.iterrows()
        ]
    
    def get_customer_insights(self):
        """Analyser le comportement des clients"""
        df = self.load_sales_data()
        
        if df.empty:
            return {}
        
        # Analyser les patterns d'achat
        insights = {
            'jour_plus_actif': df.groupby(df['Date'].dt.day_name())['Prix total'].sum().idxmax(),
            'heure_plus_active': df.groupby(df['Date'].dt.hour)['Prix total'].sum().idxmax(),
            'categorie_favorite': df.groupby('Catégorie produit')['Quantité'].sum().idxmax(),
            'produit_star': df.groupby('Produit')['Quantité'].sum().idxmax(),
            'panier_moyen_semaine': float(df[df['Jour_semaine'] < 5]['Prix total'].mean()),
            'panier_moyen_weekend': float(df[df['Jour_semaine'] >= 5]['Prix total'].mean())
        }
        
        return insights
    
    def get_stock_recommendations(self, products_dict):
        """Recommandations de stock basées sur les ventes"""
        df = self.load_sales_data()
        
        if df.empty:
            return []
        
        recommendations = []
        
        # Analyser les 30 derniers jours
        recent_df = df[df['Date'] >= (datetime.now() - timedelta(days=30))]
        
        if not recent_df.empty:
            # Calculer la vitesse de vente par produit
            product_velocity = recent_df.groupby('Produit').agg({
                'Quantité': 'sum',
                'Date': 'count'
            })
            
            product_velocity['Vitesse_jour'] = product_velocity['Quantité'] / 30
            
            for product_name, velocity in product_velocity.iterrows():
                if product_name in products_dict:
                    product = products_dict[product_name]
                    days_of_stock = product.quantite_stock / velocity['Vitesse_jour'] if velocity['Vitesse_jour'] > 0 else float('inf')
                    
                    if days_of_stock < 7:
                        recommendations.append({
                            'produit': product_name,
                            'stock_actuel': product.quantite_stock,
                            'ventes_30j': int(velocity['Quantité']),
                            'vitesse_jour': round(velocity['Vitesse_jour'], 2),
                            'jours_stock_restant': round(days_of_stock, 1),
                            'quantite_recommandee': int(velocity['Vitesse_jour'] * 30),  # Stock pour 30 jours
                            'urgence': 'haute' if days_of_stock < 3 else 'moyenne'
                        })
        
        return sorted(recommendations, key=lambda x: x['jours_stock_restant'])
    
    def export_analysis_report(self):
        """Exporter un rapport d'analyse complet"""
        analysis = {
            'date_rapport': datetime.now().isoformat(),
            'kpis': self.get_kpis(),
            'top_categories': self.get_top_categories(),
            'top_products': self.get_most_profitable_products(),
            'predictions': self.get_sales_predictions(),
            'customer_insights': self.get_customer_insights()
        }
        
        return analysis