# Prédictions
import plotly.graph_objs as go
import plotly.express as px
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_absolute_error
from datetime import datetime, timedelta
import dash_bootstrap_components as dbc
from dash import html, dcc

# Couleurs pour les graphiques
PREDICTION_COLORS = {
    'actual': '#1a73e8',
    'predicted': '#0f9d58',
    'confidence': 'rgba(15, 157, 88, 0.2)',
    'trend_up': '#0f9d58',
    'trend_down': '#ea4335',
    'neutral': '#fbbc04'
}

class SalesPredictionEngine:
    """Moteur de prédiction des ventes avec plusieurs modèles"""
    
    def __init__(self, sales_data):
        self.df = sales_data
        self.models = {}
        self.predictions = {}
        self.metrics = {}
        
    def prepare_features(self, df):
        """Préparer les features pour les modèles ML"""
        # Ajouter des features temporelles
        df['day_of_week'] = df['Date'].dt.dayofweek
        df['day_of_month'] = df['Date'].dt.day
        df['month'] = df['Date'].dt.month
        df['quarter'] = df['Date'].dt.quarter
        df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
        
        # Features de lag (ventes passées)
        for lag in [1, 7, 14, 30]:
            df[f'sales_lag_{lag}'] = df.groupby('Catégorie produit')['Prix total'].shift(lag)
        
        # Moyennes mobiles
        for window in [7, 14, 30]:
            df[f'ma_{window}'] = df.groupby('Catégorie produit')['Prix total'].transform(
                lambda x: x.rolling(window, min_periods=1).mean()
            )
        
        return df
    
    def train_models(self, category):
        """Entraîner plusieurs modèles pour une catégorie"""
        # Filtrer les données de la catégorie
        cat_df = self.df[self.df['Catégorie produit'] == category].copy()
        
        if len(cat_df) < 30:  # Pas assez de données
            return None
        
        # Préparer les features
        cat_df = self.prepare_features(cat_df)
        cat_df = cat_df.dropna()
        
        # Features pour l'entraînement
        feature_cols = ['day_of_week', 'day_of_month', 'month', 'quarter', 
                       'is_weekend', 'sales_lag_1', 'sales_lag_7', 'ma_7', 'ma_14']
        
        X = cat_df[feature_cols]
        y = cat_df['Prix total']
        
        # Diviser en train/test (80/20)
        split_index = int(len(X) * 0.8)
        X_train, X_test = X[:split_index], X[split_index:]
        y_train, y_test = y[:split_index], y[split_index:]
        
        # Modèle 1: Régression linéaire
        lr_model = LinearRegression()
        lr_model.fit(X_train, y_train)
        lr_pred = lr_model.predict(X_test)
        lr_score = r2_score(y_test, lr_pred)
        
        # Modèle 2: Random Forest
        rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
        rf_model.fit(X_train, y_train)
        rf_pred = rf_model.predict(X_test)
        rf_score = r2_score(y_test, rf_pred)
        
        # Stocker le meilleur modèle
        if rf_score > lr_score:
            self.models[category] = {
                'model': rf_model,
                'type': 'Random Forest',
                'score': rf_score,
                'features': feature_cols
            }
        else:
            self.models[category] = {
                'model': lr_model,
                'type': 'Linear Regression',
                'score': lr_score,
                'features': feature_cols
            }
        
        return self.models[category]
    
    def predict_future(self, category, days_ahead=30):
        """Prédire les ventes futures pour une catégorie"""
        if category not in self.models:
            return None
        
        model_info = self.models[category]
        model = model_info['model']
        
        # Créer un DataFrame pour les prédictions futures
        last_date = self.df['Date'].max()
        future_dates = pd.date_range(start=last_date + timedelta(days=1), 
                                   periods=days_ahead, freq='D')
        
        future_df = pd.DataFrame({'Date': future_dates})
        future_df['Catégorie produit'] = category
        
        # Ajouter les features temporelles
        future_df['day_of_week'] = future_df['Date'].dt.dayofweek
        future_df['day_of_month'] = future_df['Date'].dt.day
        future_df['month'] = future_df['Date'].dt.month
        future_df['quarter'] = future_df['Date'].dt.quarter
        future_df['is_weekend'] = (future_df['day_of_week'] >= 5).astype(int)
        
        # Pour les features de lag, utiliser les dernières valeurs connues
        cat_df = self.df[self.df['Catégorie produit'] == category]
        last_sales = cat_df['Prix total'].iloc[-30:].mean()
        
        future_df['sales_lag_1'] = last_sales
        future_df['sales_lag_7'] = last_sales * 0.9
        future_df['ma_7'] = last_sales
        future_df['ma_14'] = last_sales * 0.95
        
        # Faire les prédictions
        X_future = future_df[model_info['features']]
        predictions = model.predict(X_future)
        
        # Ajouter un intervalle de confiance
        std_dev = np.std(predictions) * 0.2  # 20% de variation
        
        return {
            'dates': future_dates,
            'predictions': predictions,
            'lower_bound': predictions - 2 * std_dev,
            'upper_bound': predictions + 2 * std_dev,
            'model_type': model_info['type'],
            'score': model_info['score']
        }

def create_prediction_dashboard(analyzer):
    """Créer un dashboard complet de prédictions"""
    
    # Charger les données
    df = analyzer.load_sales_data()
    engine = SalesPredictionEngine(df)
    
    # Entraîner les modèles pour chaque catégorie
    categories = df['Catégorie produit'].unique()
    
    cards = []
    for category in categories[:5]:  # Top 5 catégories
        model_info = engine.train_models(category)
        if model_info:
            prediction_data = engine.predict_future(category, days_ahead=30)
            
            # Créer une carte pour cette catégorie
            card = create_category_prediction_card(
                category, 
                prediction_data,
                model_info
            )
            cards.append(dbc.Col(card, md=6, lg=4, className="mb-4"))
    
    return dbc.Row(cards)

def create_category_prediction_card(category, prediction_data, model_info):
    """Créer une carte de prédiction pour une catégorie"""
    
    # Calculer les métriques
    total_predicted = np.sum(prediction_data['predictions'])
    avg_daily = np.mean(prediction_data['predictions'])
    trend = "croissante" if prediction_data['predictions'][-1] > prediction_data['predictions'][0] else "décroissante"
    
    # Créer le mini graphique
    fig = create_mini_prediction_chart(prediction_data)
    
    # Couleur selon la tendance
    trend_color = PREDICTION_COLORS['trend_up'] if trend == "croissante" else PREDICTION_COLORS['trend_down']
    
    card = dbc.Card([
        dbc.CardHeader([
            html.H5(category, className="mb-0"),
            dbc.Badge(
                f"{model_info['type']}",
                color="secondary",
                className="float-right"
            )
        ]),
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    html.H3(f"{total_predicted:,.0f} FCFA", className="text-primary mb-0"),
                    html.P("Prévision 30 jours", className="text-muted small")
                ], width=6),
                dbc.Col([
                    html.H4(f"{avg_daily:,.0f} FCFA", className="mb-0"),
                    html.P("Moyenne/jour", className="text-muted small")
                ], width=6)
            ]),
            html.Hr(),
            dcc.Graph(
                figure=fig,
                config={'displayModeBar': False},
                style={'height': '150px'}
            ),
            html.Hr(),
            dbc.Row([
                dbc.Col([
                    html.Small("Tendance", className="text-muted"),
                    html.P([
                        html.I(className=f"fas fa-arrow-{'up' if trend == 'croissante' else 'down'} mr-1",
                              style={'color': trend_color}),
                        trend.capitalize()
                    ], className="mb-0 font-weight-bold")
                ], width=6),
                dbc.Col([
                    html.Small("Fiabilité", className="text-muted"),
                    dbc.Progress(
                        value=model_info['score'] * 100,
                        color="success" if model_info['score'] > 0.8 else "warning",
                        className="mb-1"
                    ),
                    html.Small(f"{model_info['score']*100:.0f}%", className="text-muted")
                ], width=6)
            ])
        ])
    ], className="shadow-sm h-100")
    
    return card

def create_mini_prediction_chart(prediction_data):
    """Créer un mini graphique de prédiction"""
    
    fig = go.Figure()
    
    # Ligne de prédiction
    fig.add_trace(go.Scatter(
        x=prediction_data['dates'],
        y=prediction_data['predictions'],
        mode='lines',
        name='Prédiction',
        line=dict(color=PREDICTION_COLORS['predicted'], width=2),
        showlegend=False
    ))
    
    # Intervalle de confiance
    fig.add_trace(go.Scatter(
        x=prediction_data['dates'].tolist() + prediction_data['dates'].tolist()[::-1],
        y=prediction_data['upper_bound'].tolist() + prediction_data['lower_bound'].tolist()[::-1],
        fill='toself',
        fillcolor=PREDICTION_COLORS['confidence'],
        line=dict(color='rgba(255,255,255,0)'),
        showlegend=False,
        hoverinfo='skip'
    ))
    
    fig.update_layout(
        margin=dict(l=0, r=0, t=0, b=0),
        height=150,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(
            showgrid=False,
            showticklabels=False,
            zeroline=False
        ),
        yaxis=dict(
            showgrid=False,
            showticklabels=False,
            zeroline=False
        )
    )
    
    return fig

def create_advanced_prediction_chart(category, historical_data, prediction_data):
    """Créer un graphique de prédiction avancé avec historique"""
    
    fig = go.Figure()
    
    # Données historiques
    fig.add_trace(go.Scatter(
        x=historical_data['Date'],
        y=historical_data['Prix total'],
        mode='lines',
        name='Ventes réelles',
        line=dict(color=PREDICTION_COLORS['actual'], width=2)
    ))
    
    # Prédictions
    fig.add_trace(go.Scatter(
        x=prediction_data['dates'],
        y=prediction_data['predictions'],
        mode='lines',
        name='Prédictions',
        line=dict(color=PREDICTION_COLORS['predicted'], width=2, dash='dash')
    ))
    
    # Intervalle de confiance
    fig.add_trace(go.Scatter(
        x=prediction_data['dates'],
        y=prediction_data['upper_bound'],
        mode='lines',
        name='Limite supérieure',
        line=dict(width=0),
        showlegend=False,
        hoverinfo='skip'
    ))
    
    fig.add_trace(go.Scatter(
        x=prediction_data['dates'],
        y=prediction_data['lower_bound'],
        mode='lines',
        name='Limite inférieure',
        line=dict(width=0),
        fillcolor=PREDICTION_COLORS['confidence'],
        fill='tonexty',
        showlegend=False,
        hoverinfo='skip'
    ))
    
    # Ajouter une ligne verticale pour séparer historique et prédictions
    fig.add_vline(
        x=historical_data['Date'].iloc[-1],
        line_dash="dot",
        line_color="gray",
        annotation_text="Début des prédictions"
    )
    
    fig.update_layout(
        title=f"Prédictions de ventes - {category}",
        xaxis_title="Date",
        yaxis_title="Ventes ( FCFA)",
        height=400,
        hovermode='x unified',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    return fig

def create_model_comparison_chart(categories_predictions):
    """Comparer les performances des modèles entre catégories"""
    
    categories = list(categories_predictions.keys())
    scores = [pred['model_score'] for pred in categories_predictions.values()]
    model_types = [pred['model_type'] for pred in categories_predictions.values()]
    
    colors = ['#1a73e8' if mt == 'Linear Regression' else '#0f9d58' 
              for mt in model_types]
    
    fig = go.Figure(data=[
        go.Bar(
            x=categories,
            y=scores,
            marker_color=colors,
            text=[f"{s*100:.0f}%" for s in scores],
            textposition='outside'
        )
    ])
    
    fig.update_layout(
        title="Performance des modèles par catégorie",
        xaxis_title="Catégorie",
        yaxis_title="Score R² (%)",
        yaxis=dict(range=[0, 1.1]),
        height=300
    )
    
    return fig