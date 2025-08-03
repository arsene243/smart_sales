import pandas as pd
import os
from datetime import datetime
import threading

class CSVHandler:
    """Gestionnaire pour les opérations CSV"""
    
    def __init__(self):
        self.csv_file = 'ventes.csv'  # Fichier directement dans le répertoire racine
        self.lock = threading.Lock()
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        """S'assurer que le fichier CSV existe avec les bonnes colonnes"""
        if not os.path.exists(self.csv_file):
            # Créer le fichier avec les colonnes
            df = pd.DataFrame(columns=[
                'Date', 'Catégorie produit', 'Produit', 
                'Quantité', 'Prix unitaire', 'Prix total'
            ])
            df.to_csv(self.csv_file, index=False, encoding='utf-8')
    
    def read_sales_data(self):
        """Lire les données de ventes depuis le CSV"""
        with self.lock:
            try:
                df = pd.read_csv(self.csv_file, encoding='utf-8')
                # Convertir la colonne Date en datetime
                if not df.empty and 'Date' in df.columns:
                    df['Date'] = pd.to_datetime(df['Date'])
                return df
            except Exception as e:
                print(f"Erreur lecture CSV : {str(e)}")
                # Retourner un DataFrame vide avec les bonnes colonnes
                return pd.DataFrame(columns=[
                    'Date', 'Catégorie produit', 'Produit', 
                    'Quantité', 'Prix unitaire', 'Prix total'
                ])
    
    def add_sale(self, sale_data):
        """Ajouter une vente au CSV"""
        with self.lock:
            try:
                # Lire les données existantes
                df = self.read_sales_data()
                
                # Créer une nouvelle ligne
                new_sale = pd.DataFrame([sale_data])
                
                # Ajouter au DataFrame
                df = pd.concat([df, new_sale], ignore_index=True)
                
                # Sauvegarder
                df.to_csv(self.csv_file, index=False, encoding='utf-8')
                
                return True
            except Exception as e:
                print(f"Erreur ajout vente : {str(e)}")
                return False
    
    def clear_all_sales(self):
        """Vider complètement le fichier CSV des ventes"""
        with self.lock:
            try:
                # Créer un DataFrame vide avec les bonnes colonnes
                empty_df = pd.DataFrame(columns=[
                    'Date', 'Catégorie produit', 'Produit', 
                    'Quantité', 'Prix unitaire', 'Prix total'
                ])
                
                # Sauvegarder le fichier vide
                empty_df.to_csv(self.csv_file, index=False, encoding='utf-8')
                
                return True
            except Exception as e:
                print(f"Erreur clear sales : {str(e)}")
                return False
    
    def add_multiple_sales(self, sales_list):
        """Ajouter plusieurs ventes en une fois"""
        with self.lock:
            try:
                df = self.read_sales_data()
                new_sales = pd.DataFrame(sales_list)
                df = pd.concat([df, new_sales], ignore_index=True)
                df.to_csv(self.csv_file, index=False, encoding='utf-8')
                return True
            except Exception as e:
                print(f"Erreur ajout multiple : {str(e)}")
                return False
    
    def get_sales_by_date_range(self, start_date, end_date):
        """Obtenir les ventes dans une plage de dates"""
        df = self.read_sales_data()
        if df.empty:
            return df
        
        # Filtrer par dates
        mask = (df['Date'] >= start_date) & (df['Date'] <= end_date)
        return df.loc[mask]
    
    def get_sales_summary(self):
        """Obtenir un résumé des ventes"""
        df = self.read_sales_data()
        if df.empty:
            return {
                'total_ventes': 0,
                'chiffre_affaires': 0,
                'produit_plus_vendu': 'N/A',
                'categorie_principale': 'N/A'
            }
        
        return {
            'total_ventes': len(df),
            'chiffre_affaires': df['Prix total'].sum(),
            'produit_plus_vendu': df['Produit'].mode()[0] if not df['Produit'].empty else 'N/A',
            'categorie_principale': df['Catégorie produit'].mode()[0] if not df['Catégorie produit'].empty else 'N/A'
        }
    
    def get_products_by_category(self):
        """Obtenir les produits groupés par catégorie depuis le CSV"""
        df = self.read_sales_data()
        products_dict = {}
        
        if not df.empty:
            # Obtenir les produits uniques par catégorie
            for category in df['Catégorie produit'].unique():
                category_df = df[df['Catégorie produit'] == category]
                products = []
                
                # Pour chaque produit unique dans cette catégorie
                for product in category_df['Produit'].unique():
                    product_df = category_df[category_df['Produit'] == product]
                    # Prendre le dernier prix
                    last_price = product_df['Prix unitaire'].iloc[-1]
                    
                    products.append({
                        'nom': product,
                        'prix': last_price,
                        'categorie': category
                    })
                
                products_dict[category] = products
        
        return products_dict
    
    def get_categories(self):
        """Obtenir la liste des catégories uniques"""
        df = self.read_sales_data()
        if df.empty:
            # Retourner les catégories par défaut si pas de données
            return [
                'Electronic accessories',
                'Fashion accessories',
                'Food and beverages',
                'Health and beauty',
                'Home and lifestyle',
                'Sports and travel'
            ]
        return sorted(df['Catégorie produit'].unique().tolist())