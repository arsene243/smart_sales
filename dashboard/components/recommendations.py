#!/usr/bin/env python3
"""
Composants d'affichage des recommandations intelligentes
"""

import dash_bootstrap_components as dbc
from dash import html
from utils.recommendations import RecommendationEngine, get_recommendation_summary

def create_recommendations_section(products=None):
    """Créer la section complète des recommandations"""
    
    try:
        # Générer les recommandations en passant les produits si fournis
        engine = RecommendationEngine()
        recommendations = engine.generate_recommendations(products=products)
        summary = get_recommendation_summary(recommendations)
    except Exception as e:
        # En cas d'erreur, retourner une section simple
        print(f"Erreur recommandations: {e}")
        return create_simple_recommendations_section()
    
    # Couleurs selon le statut
    status_colors = {
        'critical': 'danger',
        'warning': 'warning', 
        'opportunity': 'success',
        'stable': 'info'
    }
    
    status_icons = {
        'critical': 'fas fa-exclamation-triangle',
        'warning': 'fas fa-exclamation-circle',
        'opportunity': 'fas fa-lightbulb',
        'stable': 'fas fa-check-circle'
    }
    
    color = status_colors.get(summary['status'], 'info')
    icon = status_icons.get(summary['status'], 'fas fa-info-circle')
    
    return dbc.Card([
        dbc.CardHeader([
            html.Div([
                html.H5([
                    html.I(className="fas fa-robot me-2"),
                    "Recommandations IA Smart Sales"
                ], className="mb-0 d-inline"),
                html.Span([
                    html.I(className=f"{icon} me-1"),
                    summary['priority_message']
                ], className=f"badge bg-{color} ms-2")
            ], className="d-flex justify-content-between align-items-center")
        ]),
        dbc.CardBody([
            # Résumé rapide
            create_summary_cards(summary),
            
            html.Hr(),
            
            # Liste des recommandations
            html.Div([
                html.H6([
                    html.I(className="fas fa-list-ul me-2"),
                    f"Recommandations Actives ({len(recommendations)})"
                ], className="mb-3"),
                html.Div([
                    create_recommendation_card(rec) for rec in recommendations
                ], className="row g-3")
            ]) if recommendations else html.Div([
                html.Div([
                    html.I(className="fas fa-check-circle fa-3x text-success mb-3"),
                    html.H5("Tout va bien !", className="text-success"),
                    html.P("Aucune recommandation urgente. Continuez sur cette voie !", 
                          className="text-muted")
                ], className="text-center py-4")
            ]),
            
            html.Hr(),
            
            # Conseils généraux
            create_general_tips()
        ])
    ], className="shadow-sm")

def create_summary_cards(summary):
    """Créer les cartes de résumé"""
    
    cards = [
        dbc.Col([
            html.Div([
                html.H6("Actions Urgentes", className="text-muted mb-1"),
                html.H4(str(summary['urgent']), className="mb-0 text-danger")
            ], className="text-center p-3 bg-light rounded")
        ], md=3),
        
        dbc.Col([
            html.Div([
                html.H6("Opportunités", className="text-muted mb-1"),
                html.H4(str(summary['opportunities']), className="mb-0 text-success")
            ], className="text-center p-3 bg-light rounded")
        ], md=3),
        
        dbc.Col([
            html.Div([
                html.H6("Alertes", className="text-muted mb-1"),
                html.H4(str(summary['warnings']), className="mb-0 text-warning")
            ], className="text-center p-3 bg-light rounded")
        ], md=3),
        
        dbc.Col([
            html.Div([
                html.H6("Score Santé", className="text-muted mb-1"),
                html.H4(f"{calculate_health_score(summary)}%", 
                        className=f"mb-0 text-{get_health_color(summary)}")
            ], className="text-center p-3 bg-light rounded")
        ], md=3)
    ]
    
    return dbc.Row(cards, className="mb-4")

def create_recommendation_card(recommendation):
    """Créer une carte de recommandation individuelle"""
    
    # Déterminer la taille selon la priorité
    size = "md-6" if recommendation['priority'] >= 80 else "md-6 lg-4"
    
    return dbc.Col([
        dbc.Card([
            dbc.CardBody([
                html.Div([
                    html.I(className=f"{recommendation['icon']} me-2"),
                    html.Strong(recommendation['title'])
                ], className=f"text-{recommendation['color']} mb-2"),
                
                html.P(recommendation['message'], className="mb-3 small"),
                
                # Détails si disponibles
                html.Div([
                    html.H6("Actions suggérées:", className="small text-muted mb-1"),
                    html.Ul([
                        html.Li(detail, className="small") for detail in recommendation.get('details', [])
                    ], className="mb-2 ps-3")
                ]) if recommendation.get('details') else "",
                
                # Bouton d'action
                dbc.Button([
                    html.I(className="fas fa-arrow-right me-1"),
                    recommendation['action']
                ], size="sm", color=recommendation['color'], outline=True, 
                className="w-100")
            ])
        ], className=f"h-100 border-{recommendation['color']}")
    ], className=size)

def create_general_tips():
    """Créer la section des conseils généraux"""
    
    tips = [
        {
            'icon': 'fas fa-chart-line',
            'title': 'Suivi Quotidien',
            'text': 'Consultez vos KPIs chaque matin pour identifier rapidement les tendances.'
        },
        {
            'icon': 'fas fa-users',
            'title': 'Satisfaction Client',
            'text': 'Un client satisfait génère 5x plus de revenus qu\'un nouveau client.'
        },
        {
            'icon': 'fas fa-mobile-alt',
            'title': 'Optimisation Mobile',
            'text': '70% des achats se font sur mobile. Optimisez votre expérience.'
        },
        {
            'icon': 'fas fa-sync-alt',
            'title': 'Mise à Jour Auto',
            'text': 'Ces recommandations se mettent à jour toutes les 30 secondes.'
        }
    ]
    
    return html.Div([
        html.H6([
            html.I(className="fas fa-lightbulb me-2"),
            "Conseils Smart Sales"
        ], className="mb-3"),
        dbc.Row([
            dbc.Col([
                html.Div([
                    html.I(className=f"{tip['icon']} me-2 text-primary"),
                    html.Strong(tip['title'], className="d-block mb-1"),
                    html.Small(tip['text'], className="text-muted")
                ], className="p-2")
            ], md=6, className="mb-2") for tip in tips
        ])
    ])

def calculate_health_score(summary):
    """Calculer un score de santé de l'entreprise"""
    base_score = 85
    
    # Pénalités
    urgent_penalty = summary['urgent'] * 20
    warning_penalty = summary['warnings'] * 10
    
    # Bonus
    opportunity_bonus = summary['opportunities'] * 5
    
    score = base_score - urgent_penalty - warning_penalty + opportunity_bonus
    return max(0, min(100, score))

def get_health_color(summary):
    """Obtenir la couleur selon le score de santé"""
    score = calculate_health_score(summary)
    
    if score >= 80:
        return 'success'
    elif score >= 60:
        return 'warning'
    else:
        return 'danger'

def create_simple_recommendations_section():
    """Créer une section de recommandations simplifiée en cas d'erreur"""
    return dbc.Card([
        dbc.CardHeader([
            html.H5([
                html.I(className="fas fa-robot me-2"),
                "Recommandations IA Smart Sales"
            ], className="mb-0")
        ]),
        dbc.CardBody([
            html.Div([
                html.I(className="fas fa-sync-alt fa-3x text-info mb-3"),
                html.H5("Recommandations en cours de chargement...", className="text-info"),
                html.P("Les recommandations intelligentes se mettent à jour automatiquement toutes les 30 secondes.", 
                      className="text-muted")
            ], className="text-center py-4")
        ])
    ], className="shadow-sm")