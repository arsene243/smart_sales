# App Dash
import dash
from dash import dcc, html, Input, Output, State
import dash_bootstrap_components as dbc
import plotly.graph_objs as go
import plotly.express as px
from datetime import datetime, timedelta
import pandas as pd
from flask_login import current_user
from utils.data_analysis import DataAnalyzer
from utils.csv_handler import CSVHandler
from models.product import Product
from dashboard.components.kpi_cards import create_kpi_cards
from dashboard.components.charts import (
    create_category_chart, 
    create_products_chart,
    create_monthly_evolution_chart,
    create_predictions_chart,
    create_stock_status_chart
)
from dashboard.components.recommendations import create_recommendations_section

# Thème et couleurs
THEME_COLORS = {
    'primary': '#1a73e8',
    'success': '#0f9d58',
    'danger': '#ea4335',
    'warning': '#fbbc04',
    'dark': '#202124',
    'light': '#f8f9fa'
}

def create_dash_app(flask_app):
    """Créer et configurer l'application Dash"""
    
    # Initialiser Dash avec Bootstrap
    dash_app = dash.Dash(
        __name__,
        server=flask_app,
        url_base_pathname='/dash/',
        external_stylesheets=[
            dbc.themes.BOOTSTRAP,
            'https://use.fontawesome.com/releases/v5.15.4/css/all.css'
        ],
        meta_tags=[
            {"name": "viewport", "content": "width=device-width, initial-scale=1"}
        ]
    )
    
    # Layout principal
    dash_app.layout = dbc.Container([
        dcc.Location(id='url', refresh=False),
        dcc.Interval(
            id='interval-component',
            interval=30*1000,  # Mise à jour toutes les 30 secondes
            n_intervals=0
        ),
        
        # En-tête
        dbc.Row([
            dbc.Col([
                html.Div([
                    html.H1([
                        html.I(className="fas fa-chart-line mr-3"),
                        "Tableau de Bord Smart Sales"
                    ], className="text-white mb-0"),
                    html.P("Analyse en temps réel des performances de vente", 
                          className="text-white-50 mb-0")
                ], className="p-4 bg-primary rounded-top")
            ])
        ], className="mb-4"),
        
        # Section KPIs
        html.Div(id='kpi-container', className="mb-4"),
        
        # Alertes
        html.Div(id='alerts-container', className="mb-4"),
        
        # Graphiques principaux
        dbc.Row([
            # Colonne gauche - Top catégories
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.H5([
                            html.I(className="fas fa-tags mr-2"),
                            "Top 5 Catégories"
                        ], className="mb-0")
                    ]),
                    dbc.CardBody([
                        dcc.Loading(
                            id="loading-categories",
                            type="circle",
                            children=dcc.Graph(id='category-chart')
                        )
                    ])
                ], className="shadow-sm h-100")
            ], md=6, className="mb-4"),
            
            # Colonne droite - Produits performants
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.H5([
                            html.I(className="fas fa-trophy mr-2"),
                            "Performance Produits"
                        ], className="mb-0")
                    ]),
                    dbc.CardBody([
                        dcc.Loading(
                            id="loading-products",
                            type="circle",
                            children=dcc.Graph(id='products-chart')
                        )
                    ])
                ], className="shadow-sm h-100")
            ], md=6, className="mb-4")
        ]),
        
        # Évolution mensuelle
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.H5([
                            html.I(className="fas fa-chart-area mr-2"),
                            "Évolution Mensuelle des Ventes"
                        ], className="mb-0")
                    ]),
                    dbc.CardBody([
                        dcc.Loading(
                            id="loading-evolution",
                            type="circle",
                            children=dcc.Graph(id='monthly-evolution-chart')
                        )
                    ])
                ], className="shadow-sm")
            ], width=12, className="mb-4")
        ]),
        
        # Prédictions et Stock
        dbc.Row([
            # Prédictions ML
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.H5([
                            html.I(className="fas fa-brain mr-2"),
                            "Prédictions de Ventes (30 jours)"
                        ], className="mb-0"),
                        html.Small("Basé sur la régression linéaire", className="text-muted")
                    ]),
                    dbc.CardBody([
                        dcc.Loading(
                            id="loading-predictions",
                            type="circle",
                            children=dcc.Graph(id='predictions-chart')
                        )
                    ])
                ], className="shadow-sm h-100")
            ], md=7, className="mb-4"),
            
            # État du stock
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.H5([
                            html.I(className="fas fa-boxes mr-2"),
                            "État du Stock"
                        ], className="mb-0")
                    ]),
                    dbc.CardBody([
                        dcc.Loading(
                            id="loading-stock",
                            type="circle",
                            children=dcc.Graph(id='stock-status-chart')
                        )
                    ])
                ], className="shadow-sm h-100")
            ], md=5, className="mb-4")
        ]),
        
        # Recommandations IA
        dbc.Row([
            dbc.Col([
                html.Div(id='recommendations-section')
            ], width=12, className="mb-4")
        ]),
        
        # Table des ventes récentes
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.H5([
                            html.I(className="fas fa-history mr-2"),
                            "Dernières Ventes"
                        ], className="mb-0")
                    ]),
                    dbc.CardBody([
                        html.Div(id='recent-sales-table')
                    ])
                ], className="shadow-sm")
            ], width=12, className="mb-4")
        ]),
        
        # Pied de page
        dbc.Row([
            dbc.Col([
                html.Hr(),
                html.P([
                    html.Small([
                        "Smart Sales Dashboard v1.0 | ",
                        html.I(className="fas fa-sync-alt mr-1"),
                        "Dernière mise à jour : ",
                        html.Span(id='last-update-time')
                    ], className="text-muted")
                ], className="text-center")
            ])
        ])
        
    ], fluid=True, className="p-4 bg-light min-vh-100")
    
    # Enregistrer les callbacks
    register_callbacks(dash_app)
    
    return dash_app

def register_callbacks(dash_app):
    """Enregistrer tous les callbacks de l'application"""
    
    @dash_app.callback(
        [Output('kpi-container', 'children'),
         Output('alerts-container', 'children'),
         Output('category-chart', 'figure'),
         Output('products-chart', 'figure'),
         Output('monthly-evolution-chart', 'figure'),
         Output('predictions-chart', 'figure'),
         Output('stock-status-chart', 'figure'),
         Output('recommendations-section', 'children'),
         Output('recent-sales-table', 'children'),
         Output('last-update-time', 'children')],
        [Input('interval-component', 'n_intervals')]
    )
    def update_dashboard(n):
        """Mettre à jour tout le dashboard"""
        
        try:
            print(f"=== Callback dashboard appelé (n={n}) ===")
            
            # Initialiser l'analyseur
            analyzer = DataAnalyzer()
            
            # Obtenir toutes les données
            kpis = analyzer.get_kpis()
            print(f"KPIs obtenus: {kpis is not None}")
            
            top_categories = analyzer.get_top_categories()
            print(f"Categories obtenues: {len(top_categories) if top_categories else 0}")
            
            profitable_products = analyzer.get_most_profitable_products(limit=5)
            loss_products = analyzer.get_least_profitable_products(limit=5)
            monthly_evolution = analyzer.get_monthly_sales_evolution()
            predictions = analyzer.get_sales_predictions()
            
            # État du stock
            products = Product.query.all()
            stock_data = {
                'En stock': sum(1 for p in products if not p.en_rupture and not p.is_low_stock()),
                'Stock faible': sum(1 for p in products if p.is_low_stock()),
                'Rupture': sum(1 for p in products if p.en_rupture)
            }
            
            # Créer les composants
            kpi_cards = create_kpi_cards(kpis)
            alerts = create_alerts(products)
            
            # Créer les graphiques
            print("Création des graphiques...")
            from plotly.graph_objs import Figure
            
            try:
                category_fig = create_category_chart(top_categories)
                print(f"Category chart: {len(category_fig.data) if category_fig.data else 0} traces")
            except Exception as e:
                print(f"Erreur category chart: {e}")
                category_fig = Figure()
            
            try:
                products_fig = create_products_chart(profitable_products, loss_products)
                print("Products chart OK")
            except Exception as e:
                print(f"Erreur products chart: {e}")
                products_fig = Figure()
                
            try:
                evolution_fig = create_monthly_evolution_chart(monthly_evolution)
                print("Evolution chart OK")
            except Exception as e:
                print(f"Erreur evolution chart: {e}")
                evolution_fig = Figure()
                
            try:
                predictions_fig = create_predictions_chart(predictions)
                print("Predictions chart OK")
            except Exception as e:
                print(f"Erreur predictions chart: {e}")
                predictions_fig = Figure()
                
            try:
                stock_fig = create_stock_status_chart(stock_data)
                print("Stock chart OK")
            except Exception as e:
                print(f"Erreur stock chart: {e}")
                stock_fig = Figure()
            
            # Recommandations IA (mise à jour automatique)  
            try:
                recommendations_section = create_recommendations_section(products=products)
                print("Recommandations créées avec succès")
            except Exception as rec_error:
                print(f"Erreur recommandations: {rec_error}")
                recommendations_section = html.Div("Chargement des recommandations...")
            
            # Table des ventes récentes
            try:
                recent_sales = create_recent_sales_table()
                print("Table ventes récentes créée avec succès")
            except Exception as sales_error:
                print(f"Erreur table ventes: {sales_error}")
                recent_sales = html.Div("Chargement des ventes...")
            
            # Heure de mise à jour
            update_time = datetime.now().strftime("%H:%M:%S")
            
            print("=== Callback dashboard terminé avec succès ===")
            
            return (kpi_cards, alerts, category_fig, products_fig, 
                    evolution_fig, predictions_fig, stock_fig, 
                    recommendations_section, recent_sales, update_time)
                    
        except Exception as e:
            print(f"ERREUR dans callback dashboard: {e}")
            import traceback
            traceback.print_exc()
            
            # Retourner des valeurs par défaut en cas d'erreur
            from plotly.graph_objs import Figure
            empty_fig = Figure()
            
            return (
                html.Div("Erreur de chargement"), 
                html.Div(), 
                empty_fig, empty_fig, empty_fig, empty_fig, empty_fig,
                html.Div("Erreur recommandations"),
                html.Div("Erreur ventes"), 
                "Erreur"
            )

def create_alerts(products):
    """Créer les alertes de stock"""
    alerts = []
    
    # Produits en rupture
    out_of_stock = [p for p in products if p.en_rupture]
    if out_of_stock:
        alerts.append(
            dbc.Alert([
                html.I(className="fas fa-exclamation-triangle mr-2"),
                f"ATTENTION : {len(out_of_stock)} produit(s) en rupture de stock !",
                html.Ul([html.Li(p.nom) for p in out_of_stock[:3]]),
                "..." if len(out_of_stock) > 3 else ""
            ], color="danger", dismissable=True)
        )
    
    # Produits avec stock faible
    low_stock = [p for p in products if p.is_low_stock()]
    if low_stock:
        alerts.append(
            dbc.Alert([
                html.I(className="fas fa-info-circle mr-2"),
                f"{len(low_stock)} produit(s) avec stock faible",
            ], color="warning", dismissable=True)
        )
    
    return html.Div(alerts)

def create_recent_sales_table():
    """Créer la table des ventes récentes"""
    csv_handler = CSVHandler()
    df = csv_handler.read_sales_data()
    
    if df.empty:
        return html.P("Aucune vente récente", className="text-muted text-center")
    
    # Prendre les 10 dernières ventes
    recent_df = df.nlargest(10, 'Date')[['Date', 'Catégorie produit', 'Produit', 'Quantité', 'Prix total']]
    recent_df['Date'] = recent_df['Date'].dt.strftime('%d/%m %H:%M')
    recent_df['Prix total'] = recent_df['Prix total'].apply(lambda x: f"{x:.2f} FCFA")
    
    return dbc.Table.from_dataframe(
        recent_df,
        striped=True,
        hover=True,
        responsive=True,
        className="mb-0"
    )