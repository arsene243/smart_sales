# Callbacks
from dash import Input, Output, State, callback_context
import dash_bootstrap_components as dbc
from dash import html, dcc
import plotly.graph_objs as go
from datetime import datetime, timedelta
import pandas as pd
from utils.data_analysis import DataAnalyzer
from models.product import Product, StockMovement
from models.user import Purchase
from app import db

def register_advanced_callbacks(dash_app):
    """Enregistrer des callbacks avancés pour l'interactivité"""
    
    @dash_app.callback(
        Output('date-filter-output', 'children'),
        [Input('date-range-picker', 'start_date'),
         Input('date-range-picker', 'end_date')]
    )
    def update_date_filter(start_date, end_date):
        """Mettre à jour les graphiques selon la période sélectionnée"""
        if start_date and end_date:
            analyzer = DataAnalyzer()
            
            # Filtrer les données
            df = analyzer.load_sales_data()
            mask = (df['Date'] >= start_date) & (df['Date'] <= end_date)
            filtered_df = df.loc[mask]
            
            # Calculer les métriques pour la période
            metrics = {
                'total_sales': len(filtered_df),
                'total_revenue': float(filtered_df['Prix total'].sum()),
                'avg_basket': float(filtered_df['Prix total'].mean())
            }
            
            return dbc.Alert(
                f"Période sélectionnée : {metrics['total_sales']} ventes, "
                f"{metrics['total_revenue']:,.2f} FCFA de CA",
                color="info"
            )
        return ""
    
    @dash_app.callback(
        Output('product-detail-modal', 'is_open'),
        Output('product-detail-content', 'children'),
        [Input('products-chart', 'clickData')],
        [State('product-detail-modal', 'is_open')]
    )
    def display_product_details(clickData, is_open):
        """Afficher les détails d'un produit au clic"""
        if clickData:
            product_name = clickData['points'][0]['x']
            
            # Récupérer les informations du produit
            product = Product.query.filter_by(nom=product_name).first()
            
            if product:
                # Historique des mouvements
                movements = StockMovement.query.filter_by(product_id=product.id)\
                    .order_by(StockMovement.date_mouvement.desc())\
                    .limit(10).all()
                
                content = [
                    html.H4(product.nom),
                    html.Hr(),
                    dbc.Row([
                        dbc.Col([
                            html.P([html.Strong("Catégorie: "), product.categorie]),
                            html.P([html.Strong("Prix unitaire: "), f"{product.prix_unitaire:.2f} FCFA"]),
                            html.P([html.Strong("Stock actuel: "), f"{product.quantite_stock} {product.unite_mesure}"]),
                            html.P([html.Strong("Statut: "), 
                                   dbc.Badge(product.get_stock_status(), 
                                           color=product.get_stock_color())])
                        ], md=6),
                        dbc.Col([
                            html.P([html.Strong("Total vendu: "), f"{product.total_vendu} unités"]),
                            html.P([html.Strong("CA généré: "), f"{product.revenus_generes:.2f} FCFA"]),
                            html.P([html.Strong("Valeur stock: "), f"{product.calculate_value():.2f} FCFA"]),
                            html.P([html.Strong("Seuil alerte: "), f"{product.seuil_alerte} unités"])
                        ], md=6)
                    ]),
                    html.Hr(),
                    html.H5("Historique des mouvements"),
                    create_movements_table(movements)
                ]
                
                return True, content
        
        return False, []
    
    @dash_app.callback(
        Output('export-report', 'data'),
        [Input('export-button', 'n_clicks')],
        [State('export-format', 'value'),
         State('date-range-picker', 'start_date'),
         State('date-range-picker', 'end_date')]
    )
    def export_report(n_clicks, format_type, start_date, end_date):
        """Exporter les données dans différents formats"""
        if n_clicks:
            analyzer = DataAnalyzer()
            
            if format_type == 'excel':
                # Créer un fichier Excel avec plusieurs feuilles
                with pd.ExcelWriter('rapport_smart_sales.xlsx') as writer:
                    # Feuille 1: KPIs
                    kpis_df = pd.DataFrame([analyzer.get_kpis()])
                    kpis_df.to_excel(writer, sheet_name='KPIs', index=False)
                    
                    # Feuille 2: Ventes
                    sales_df = analyzer.load_sales_data()
                    if start_date and end_date:
                        mask = (sales_df['Date'] >= start_date) & (sales_df['Date'] <= end_date)
                        sales_df = sales_df.loc[mask]
                    sales_df.to_excel(writer, sheet_name='Ventes', index=False)
                    
                    # Feuille 3: Produits
                    products = Product.query.all()
                    products_data = [p.to_dict() for p in products]
                    products_df = pd.DataFrame(products_data)
                    products_df.to_excel(writer, sheet_name='Produits', index=False)
                
                return dcc.send_file('rapport_smart_sales.xlsx')
            
            elif format_type == 'pdf':
                # Utiliser PDFGenerator pour créer un rapport
                from utils.pdf_generator import PDFGenerator
                pdf_gen = PDFGenerator()
                
                period_data = {
                    'total_revenue': analyzer.get_kpis()['chiffre_affaires_total'],
                    'total_sales': analyzer.get_kpis()['nombre_ventes_total'],
                    'average_basket': analyzer.get_kpis()['panier_moyen'],
                    'total_products': sum(p.total_vendu for p in Product.query.all()),
                    'top_categories': {cat['categorie']: cat['chiffre_affaires'] 
                                     for cat in analyzer.get_top_categories()}
                }
                
                pdf_path = pdf_gen.generate_sales_report(
                    period_data,
                    datetime.strptime(start_date, '%Y-%m-%d') if start_date else datetime(2025, 1, 1),
                    datetime.strptime(end_date, '%Y-%m-%d') if end_date else datetime.now()
                )
                
                return dcc.send_file(pdf_path)
        
        return None
    
    @dash_app.callback(
        Output('live-notifications', 'children'),
        [Input('interval-component', 'n_intervals')]
    )
    def update_notifications(n):
        """Afficher des notifications en temps réel"""
        notifications = []
        
        # Vérifier les nouvelles ventes
        recent_sale = Purchase.query.order_by(Purchase.date_achat.desc()).first()
        if recent_sale and (datetime.now() - recent_sale.date_achat).seconds < 60:
            notifications.append(
                dbc.Toast(
                    [html.P(f"Nouvelle vente : {recent_sale.montant_total:.2f} FCFA", className="mb-0")],
                    header="Vente réalisée !",
                    icon="success",
                    duration=4000,
                    style={"position": "fixed", "top": 66, "right": 10, "width": 350}
                )
            )
        
        # Vérifier les ruptures de stock
        out_of_stock = Product.query.filter_by(en_rupture=True).count()
        if out_of_stock > 0:
            notifications.append(
                dbc.Toast(
                    [html.P(f"{out_of_stock} produit(s) en rupture de stock", className="mb-0")],
                    header="Alerte Stock",
                    icon="danger",
                    duration=6000,
                    style={"position": "fixed", "top": 140, "right": 10, "width": 350}
                )
            )
        
        return html.Div(notifications)
    
    @dash_app.callback(
        Output('comparison-modal', 'is_open'),
        Output('comparison-content', 'children'),
        [Input('compare-button', 'n_clicks')],
        [State('comparison-period-1', 'value'),
         State('comparison-period-2', 'value')]
    )
    def show_comparison(n_clicks, period1, period2):
        """Comparer deux périodes"""
        if n_clicks:
            analyzer = DataAnalyzer()
            df = analyzer.load_sales_data()
            
            # Calculer les métriques pour chaque période
            metrics1 = calculate_period_metrics(df, period1)
            metrics2 = calculate_period_metrics(df, period2)
            
            # Créer le contenu de comparaison
            content = [
                html.H4("Comparaison des périodes"),
                dbc.Row([
                    dbc.Col([
                        html.H5(f"Période 1: {period1}"),
                        create_metrics_card(metrics1)
                    ], md=6),
                    dbc.Col([
                        html.H5(f"Période 2: {period2}"),
                        create_metrics_card(metrics2)
                    ], md=6)
                ]),
                html.Hr(),
                create_comparison_charts(metrics1, metrics2)
            ]
            
            return True, content
        
        return False, []

def create_movements_table(movements):
    """Créer une table des mouvements de stock"""
    if not movements:
        return html.P("Aucun mouvement enregistré", className="text-muted")
    
    rows = []
    for mov in movements:
        color = "success" if mov.type_mouvement == "entree" else "danger"
        rows.append(
            html.Tr([
                html.Td(mov.date_mouvement.strftime("%d/%m %H:%M")),
                html.Td(dbc.Badge(mov.type_mouvement, color=color)),
                html.Td(f"{'+' if mov.type_mouvement == 'entree' else '-'}{mov.quantite}"),
                html.Td(mov.raison or "-"),
                html.Td(mov.user.username if mov.user else "-")
            ])
        )
    
    return dbc.Table([
        html.Thead([
            html.Tr([
                html.Th("Date"),
                html.Th("Type"),
                html.Th("Quantité"),
                html.Th("Raison"),
                html.Th("Par")
            ])
        ]),
        html.Tbody(rows)
    ], striped=True, hover=True, size="sm")

def calculate_period_metrics(df, period):
    """Calculer les métriques pour une période donnée"""
    # Logique de filtrage selon la période
    # (à implémenter selon vos besoins)
    return {
        'total_sales': len(df),
        'total_revenue': float(df['Prix total'].sum()),
        'avg_basket': float(df['Prix total'].mean()),
        'top_product': df.groupby('Produit')['Quantité'].sum().idxmax() if not df.empty else "N/A"
    }

def create_metrics_card(metrics):
    """Créer une carte de métriques"""
    return dbc.Card([
        dbc.CardBody([
            html.P([html.Strong("Ventes: "), f"{metrics['total_sales']}"]),
            html.P([html.Strong("CA Total: "), f"{metrics['total_revenue']:,.2f} FCFA"]),
            html.P([html.Strong("Panier Moyen: "), f"{metrics['avg_basket']:.2f} FCFA"]),
            html.P([html.Strong("Top Produit: "), metrics['top_product']])
        ])
    ])

def create_comparison_charts(metrics1, metrics2):
    """Créer des graphiques de comparaison"""
    # Implémenter les graphiques de comparaison
    pass