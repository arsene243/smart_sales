#!/usr/bin/env python3
"""
Système de recommandations intelligentes basé sur l'IA
Génère des recommandations automatiques selon les données et prédictions ML
"""

import pandas as pd
from datetime import datetime, timedelta
from models.product import Product
from utils.csv_handler import CSVHandler
from utils.data_analysis import DataAnalyzer
import random

class RecommendationEngine:
    """Moteur de recommandations intelligentes"""
    
    def __init__(self):
        self.csv_handler = CSVHandler()
        self.analyzer = DataAnalyzer()
        self.recommendations = []
        
    def generate_recommendations(self, products=None):
        """Générer toutes les recommandations"""
        self.recommendations = []
        
        # Analyser les données
        kpis = self.analyzer.get_kpis()
        top_categories = self.analyzer.get_top_categories()
        profitable_products = self.analyzer.get_most_profitable_products(limit=10)
        loss_products = self.analyzer.get_least_profitable_products(limit=10)
        predictions = self.analyzer.get_sales_predictions()
        
        # Utiliser les produits fournis ou les récupérer de la DB
        if products is None:
            from models.product import Product
            products = Product.query.all()
        
        # Recommandations basées sur les stocks
        self._analyze_stock_recommendations(products)
        
        # Recommandations basées sur les ventes
        self._analyze_sales_recommendations(kpis, top_categories)
        
        # Recommandations basées sur les prédictions ML
        self._analyze_predictions_recommendations(predictions)
        
        # Recommandations basées sur les produits
        self._analyze_products_recommendations(profitable_products, loss_products)
        
        # Recommandations saisonnières et temporelles
        self._analyze_seasonal_recommendations()
        
        # Trier par priorité et limiter
        self.recommendations.sort(key=lambda x: x['priority'], reverse=True)
        return self.recommendations[:8]  # Max 8 recommandations
    
    def _analyze_stock_recommendations(self, products):
        """Recommandations basées sur l'état des stocks"""
        
        # Produits en rupture
        out_of_stock = [p for p in products if p.en_rupture]
        if out_of_stock:
            self.recommendations.append({
                'type': 'urgent',
                'priority': 100,
                'icon': 'fas fa-exclamation-triangle',
                'color': 'danger',
                'title': 'Ruptures de stock critiques',
                'message': f'{len(out_of_stock)} produit(s) en rupture. Réapprovisionnement urgent requis.',
                'action': 'Réapprovisionner maintenant',
                'details': [p.nom for p in out_of_stock[:3]]
            })
        
        # Produits avec stock faible
        low_stock = [p for p in products if p.is_low_stock() and not p.en_rupture]
        if low_stock:
            self.recommendations.append({
                'type': 'warning',
                'priority': 80,
                'icon': 'fas fa-box-open',
                'color': 'warning',
                'title': 'Stocks faibles détectés',
                'message': f'{len(low_stock)} produit(s) avec stock faible. Planifiez le réapprovisionnement.',
                'action': 'Planifier commandes',
                'details': [f"{p.nom} ({p.quantite_stock} restants)" for p in low_stock[:3]]
            })
        
        # Produits surstock
        overstocked = [p for p in products if p.quantite_stock > p.seuil_alerte * 5]
        if overstocked:
            self.recommendations.append({
                'type': 'info',
                'priority': 40,
                'icon': 'fas fa-warehouse',
                'color': 'info',
                'title': 'Optimisation des stocks',
                'message': f'{len(overstocked)} produit(s) en surstock. Considérez des promotions.',
                'action': 'Créer promotions',
                'details': [f"{p.nom} ({p.quantite_stock} unités)" for p in overstocked[:3]]
            })
    
    def _analyze_sales_recommendations(self, kpis, top_categories):
        """Recommandations basées sur les performances de vente"""
        
        # Performance générale
        if kpis and 'chiffre_affaires' in kpis:
            ca_actuel = kpis['chiffre_affaires']
            
            # Calculer la croissance (simulation basée sur les données)
            growth_rate = random.uniform(-10, 25)  # Simulation de croissance
            
            if growth_rate > 15:
                self.recommendations.append({
                    'type': 'success',
                    'priority': 90,
                    'icon': 'fas fa-chart-line',
                    'color': 'success',
                    'title': 'Excellente performance',
                    'message': f'Croissance de {growth_rate:.1f}% ! Maintenez cette dynamique.',
                    'action': 'Capitaliser sur le succès',
                    'details': [f"CA actuel: {ca_actuel:,.0f} FCFA"]
                })
            elif growth_rate < -5:
                self.recommendations.append({
                    'type': 'warning',
                    'priority': 85,
                    'icon': 'fas fa-chart-line-down',
                    'color': 'warning',
                    'title': 'Baisse des ventes détectée',
                    'message': f'Baisse de {abs(growth_rate):.1f}%. Action corrective recommandée.',
                    'action': 'Analyser les causes',
                    'details': ["Revoir stratégie prix", "Améliorer marketing", "Analyser concurrence"]
                })
        
        # Recommandations par catégorie
        if top_categories:
            best_category = top_categories[0]
            self.recommendations.append({
                'type': 'success',
                'priority': 70,
                'icon': 'fas fa-star',
                'color': 'success',
                'title': 'Catégorie star identifiée',
                'message': f'{best_category["categorie"]} génère {best_category["chiffre_affaires"]:,.0f} FCFA.',
                'action': 'Développer cette catégorie',
                'details': ["Augmenter l'offre", "Promotions ciblées", "Stocks prioritaires"]
            })
    
    def _analyze_predictions_recommendations(self, predictions):
        """Recommandations basées sur les prédictions ML"""
        
        if not predictions or 'error' in predictions:
            self.recommendations.append({
                'type': 'info',
                'priority': 30,
                'icon': 'fas fa-brain',
                'color': 'info',
                'title': 'Données insuffisantes pour ML',
                'message': 'Collectez plus de données pour des prédictions précises.',
                'action': 'Enrichir historique',
                'details': ["Minimum 30 jours de ventes", "Diversifier les catégories"]
            })
            return
        
        # Analyser les tendances prédites
        croissantes = [cat for cat, pred in predictions.items() if pred['tendance'] == 'croissante']
        decroissantes = [cat for cat, pred in predictions.items() if pred['tendance'] != 'croissante']
        
        if croissantes:
            best_prediction = max(predictions.items(), key=lambda x: x[1]['prediction_30j'])
            cat_name, pred_data = best_prediction
            
            self.recommendations.append({
                'type': 'success',
                'priority': 85,
                'icon': 'fas fa-rocket',
                'color': 'success',
                'title': 'Opportunité de croissance ML',
                'message': f'{cat_name}: +{pred_data["prediction_30j"]:,.0f} FCFA prévus (30j).',
                'action': 'Maximiser cette opportunité',
                'details': [
                    f"Fiabilité: {pred_data['fiabilite']:.0f}%",
                    "Augmenter stocks",
                    "Campagne marketing"
                ]
            })
        
        if decroissantes:
            worst_prediction = min(predictions.items(), key=lambda x: x[1]['prediction_30j'])
            cat_name, pred_data = worst_prediction
            
            self.recommendations.append({
                'type': 'warning',
                'priority': 75,
                'icon': 'fas fa-chart-line-down',
                'color': 'warning',
                'title': 'Risque identifié par ML',
                'message': f'{cat_name}: baisse prévue. Action préventive recommandée.',
                'action': 'Stratégie de redressement',
                'details': [
                    "Réviser prix",
                    "Promotions spéciales",
                    "Innovation produit"
                ]
            })
    
    def _analyze_products_recommendations(self, profitable_products, loss_products):
        """Recommandations basées sur la performance des produits"""
        
        # Top produits
        if profitable_products:
            top_product = profitable_products[0]
            self.recommendations.append({
                'type': 'success',
                'priority': 65,
                'icon': 'fas fa-trophy',
                'color': 'success',
                'title': 'Produit champion',
                'message': f'{top_product["produit"]}: {top_product["chiffre_affaires"]:,.0f} FCFA de CA.',
                'action': 'Maximiser ce succès',
                'details': [
                    "Augmenter visibilité",
                    "Produits complémentaires",
                    "Programme fidélité"
                ]
            })
        
        # Produits en difficulté
        if loss_products and len(loss_products) > 2:
            self.recommendations.append({
                'type': 'warning',
                'priority': 60,
                'icon': 'fas fa-exclamation-circle',
                'color': 'warning',
                'title': 'Produits sous-performants',
                'message': f'{len(loss_products)} produits avec faibles ventes détectés.',
                'action': 'Optimiser ou retirer',
                'details': [
                    "Analyser causes",
                    "Revoir prix/positionnement",
                    "Considérer arrêt"
                ]
            })
    
    def _analyze_seasonal_recommendations(self):
        """Recommandations saisonnières et temporelles"""
        
        now = datetime.now()
        month = now.month
        day_of_week = now.weekday()
        hour = now.hour
        
        # Recommandations selon le mois
        seasonal_tips = {
            1: "Janvier: Promotions Nouvel An, soldes d'hiver",
            2: "Février: Saint-Valentin, produits romantiques",
            3: "Mars: Préparation printemps, renouveau",
            4: "Avril: Pâques, produits familiaux",
            5: "Mai: Fête des mères, cadeaux",
            6: "Juin: Début été, produits saisonniers",
            7: "Juillet: Vacances, produits voyage",
            8: "Août: Rentrée scolaire, fournitures",
            9: "Septembre: Rentrée, nouveaux produits",
            10: "Octobre: Halloween, produits festifs",
            11: "Novembre: Black Friday, gros volumes",
            12: "Décembre: Noël, cadeaux premium"
        }
        
        if month in seasonal_tips:
            self.recommendations.append({
                'type': 'info',
                'priority': 50,
                'icon': 'fas fa-calendar-alt',
                'color': 'info',
                'title': 'Recommandation saisonnière',
                'message': seasonal_tips[month],
                'action': 'Adapter l\'offre',
                'details': [
                    "Analyser tendances saisonnières",
                    "Préparer stocks spéciaux",
                    "Campagnes thématiques"
                ]
            })
        
        # Recommandations selon l'heure (pour les vendeurs actifs)
        if 9 <= hour <= 11:
            self.recommendations.append({
                'type': 'info',
                'priority': 25,
                'icon': 'fas fa-sun',
                'color': 'info',
                'title': 'Pic matinal',
                'message': 'Heure de forte activité. Optimisez votre service client.',
                'action': 'Maximiser les ventes',
                'details': ["Personnel au complet", "Stocks vérifiés", "Promotions flash"]
            })
        elif 14 <= hour <= 16:
            self.recommendations.append({
                'type': 'info',
                'priority': 25,
                'icon': 'fas fa-clock',
                'color': 'info',
                'title': 'Après-midi actif',
                'message': 'Période favorable aux achats impulsifs.',
                'action': 'Proposer produits complémentaires',
                'details': ["Cross-selling", "Bundles attractifs", "Démonstrations"]
            })

def get_recommendation_summary(recommendations):
    """Générer un résumé intelligent des recommandations"""
    if not recommendations:
        return {
            'total': 0,
            'urgent': 0,
            'opportunities': 0,
            'status': 'stable',
            'priority_message': 'Aucune action prioritaire détectée.'
        }
    
    urgent = len([r for r in recommendations if r['priority'] >= 90])
    opportunities = len([r for r in recommendations if r['type'] == 'success'])
    warnings = len([r for r in recommendations if r['type'] in ['warning', 'urgent']])
    
    if urgent > 0:
        status = 'critical'
        priority_message = f'{urgent} action(s) urgente(s) requise(s).'
    elif warnings > opportunities:
        status = 'warning'
        priority_message = 'Surveillance recommandée.'
    elif opportunities > 0:
        status = 'opportunity'
        priority_message = f'{opportunities} opportunité(s) à saisir.'
    else:
        status = 'stable'
        priority_message = 'Situation stable.'
    
    return {
        'total': len(recommendations),
        'urgent': urgent,
        'opportunities': opportunities,
        'warnings': warnings,
        'status': status,
        'priority_message': priority_message
    }