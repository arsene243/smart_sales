import plotly.graph_objs as go
import plotly.express as px
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Palette de couleurs cohérente
COLORS = {
    'primary': '#1a73e8',
    'secondary': '#ea4335',
    'success': '#0f9d58',
    'warning': '#fbbc04',
    'info': '#4285f4',
    'gradient': ['#1a73e8', '#4285f4', '#0f9d58', '#fbbc04', '#ea4335']
}

def create_category_chart(top_categories):
    """Créer un graphique en barres horizontales pour les catégories"""
    
    if not top_categories:
        return create_empty_chart("Aucune donnée disponible")
    
    categories = [cat['categorie'] for cat in top_categories]
    revenues = [cat['chiffre_affaires'] for cat in top_categories]
    
    fig = go.Figure(data=[
        go.Bar(
            y=categories,
            x=revenues,
            orientation='h',
            marker=dict(
                color=revenues,
                colorscale='Blues',
                showscale=False,
                line=dict(color='white', width=2)
            ),
            text=[f'{rev:,.0f} FCFA' for rev in revenues],
            textposition='auto',
            hovertemplate='<b>%{y}</b><br>CA: %{x:,.2f} FCFA<extra></extra>'
        )
    ])
    
    fig.update_layout(
        title=None,
        xaxis_title="Chiffre d'affaires (FCFA)",
        yaxis_title=None,
        height=350,
        margin=dict(l=20, r=20, t=20, b=40),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(
            gridcolor='rgba(128,128,128,0.2)',
            showgrid=True,
            zeroline=True,
            zerolinecolor='rgba(128,128,128,0.2)'
        ),
        yaxis=dict(
            showgrid=False,
            categoryorder='total ascending'
        ),
        font=dict(size=12)
    )
    
    return fig

def create_products_chart(profitable_products, loss_products):
    """Créer un graphique combiné pour les produits performants et moins performants"""
    
    if not profitable_products and not loss_products:
        return create_empty_chart("Aucune donnée disponible")
    
    # Top 5 produits rentables
    top_products = profitable_products[:5] if profitable_products else []
    top_names = [p['produit'][:20] + '...' if len(p['produit']) > 20 else p['produit'] 
                 for p in top_products]
    top_values = [p['chiffre_affaires'] for p in top_products]
    
    # 5 produits les moins performants
    bottom_products = loss_products[:5] if loss_products else []
    bottom_names = [p['produit'][:20] + '...' if len(p['produit']) > 20 else p['produit'] 
                    for p in bottom_products]
    bottom_values = [p['chiffre_affaires'] for p in bottom_products]
    
    fig = go.Figure()
    
    # Produits rentables
    if top_names:
        fig.add_trace(go.Bar(
            name='Top Produits',
            x=top_names,
            y=top_values,
            marker_color=COLORS['success'],
            text=[f'{val:,.0f} FCFA' for val in top_values],
            textposition='outside',
            hovertemplate='<b>%{x}</b><br>CA: %{y:,.2f} FCFA<extra></extra>'
        ))
    
    # Produits moins performants
    if bottom_names:
        fig.add_trace(go.Bar(
            name='À améliorer',
            x=bottom_names,
            y=bottom_values,
            marker_color=COLORS['warning'],
            text=[f'{val:,.0f} FCFA' for val in bottom_values],
            textposition='outside',
            hovertemplate='<b>%{x}</b><br>CA: %{y:,.2f} FCFA<extra></extra>'
        ))
    
    fig.update_layout(
        title=None,
        xaxis_title=None,
        yaxis_title="Chiffre d'affaires (FCFA)",
        height=350,
        margin=dict(l=20, r=20, t=20, b=80),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(
            tickangle=-45,
            showgrid=False
        ),
        yaxis=dict(
            gridcolor='rgba(128,128,128,0.2)',
            showgrid=True,
            zeroline=True
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        barmode='group'
    )
    
    return fig

def create_monthly_evolution_chart(monthly_evolution):
    """Créer un graphique d'évolution mensuelle avec tendance"""
    
    if not monthly_evolution:
        return create_empty_chart("Aucune donnée disponible")
    
    # Préparer les données
    df = pd.DataFrame(monthly_evolution)
    df['date'] = pd.to_datetime(df.apply(lambda x: f"{x['annee']}-{x['mois']:02d}-01", axis=1))
    df = df.sort_values('date')
    
    fig = go.Figure()
    
    # Ligne principale
    fig.add_trace(go.Scatter(
        x=df['date'],
        y=df['chiffre_affaires'],
        mode='lines+markers',
        name='Chiffre d\'affaires',
        line=dict(color=COLORS['primary'], width=3),
        marker=dict(size=8, color=COLORS['primary']),
        fill='tonexty',
        fillcolor='rgba(26, 115, 232, 0.1)',
        hovertemplate='<b>%{x|%B %Y}</b><br>CA: %{y:,.2f} FCFA<extra></extra>'
    ))
    
    # Ajouter une ligne de tendance
    if len(df) > 1:
        z = np.polyfit(range(len(df)), df['chiffre_affaires'], 1)
        p = np.poly1d(z)
        fig.add_trace(go.Scatter(
            x=df['date'],
            y=p(range(len(df))),
            mode='lines',
            name='Tendance',
            line=dict(dash='dash', color=COLORS['secondary'], width=2),
            hoverinfo='skip'
        ))
    
    # Annotations pour les valeurs maximales et minimales
    if len(df) > 0:
        max_idx = df['chiffre_affaires'].idxmax()
        min_idx = df['chiffre_affaires'].idxmin()
        
        fig.add_annotation(
            x=df.loc[max_idx, 'date'],
            y=df.loc[max_idx, 'chiffre_affaires'],
            text=f"Max: {df.loc[max_idx, 'chiffre_affaires']:,.0f} FCFA",
            showarrow=True,
            arrowhead=2,
            bgcolor=COLORS['success'],
            bordercolor=COLORS['success'],
            font=dict(color='white', size=10),
            ax=0,
            ay=-40
        )
    
    fig.update_layout(
        title=None,
        xaxis_title="Mois",
        yaxis_title="Chiffre d'affaires (FCFA)",
        height=400,
        margin=dict(l=20, r=20, t=20, b=40),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(
            gridcolor='rgba(128,128,128,0.2)',
            showgrid=True,
            tickformat='%b %Y'
        ),
        yaxis=dict(
            gridcolor='rgba(128,128,128,0.2)',
            showgrid=True,
            zeroline=True
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        hovermode='x unified'
    )
    
    return fig

def create_predictions_chart(predictions):
    """
    Créer un graphique en barres des prédictions ML
    
    NOTE: Bien que ce soit un graphique en barres (plus lisible), les données affichées
    proviennent d'un modèle de régression linéaire qui analyse :
    - Les tendances historiques de vente par catégorie
    - Les coefficients de régression pour prédire la croissance/décroissance
    - Le taux de croissance journalier calculé par régression linéaire
    - La fiabilité basée sur le coefficient de corrélation R²
    
    La régression linéaire fonctionne en arrière-plan pour calculer les prédictions,
    mais l'affichage en barres permet une meilleure compréhension visuelle.
    """
    
    if not predictions or 'error' in predictions:
        return create_empty_chart("Données insuffisantes pour les prédictions ML")
    
    # Extraire les données des prédictions de régression linéaire
    categories = list(predictions.keys())
    predictions_30j = [pred['prediction_30j'] for pred in predictions.values()]
    tendances = [pred['tendance'] for pred in predictions.values()]
    fiabilites = [pred['fiabilite'] for pred in predictions.values()]
    coefficients = [pred['coefficient'] for pred in predictions.values()]
    
    # Couleurs selon la tendance (résultat de la régression)
    colors = [COLORS['success'] if t == 'croissante' else COLORS['warning'] for t in tendances]
    
    fig = go.Figure()
    
    # Graphique en barres des prédictions (issues de la régression linéaire)
    fig.add_trace(go.Bar(
        x=categories,
        y=predictions_30j,
        marker_color=colors,
        name='Prédiction 30 jours',
        hovertemplate='<b>%{x}</b><br>' +
                     'Prédiction ML: %{y:,.0f} FCFA<br>' +
                     'Tendance: %{customdata[0]}<br>' +
                     'Coefficient régression: %{customdata[1]:.2f}<br>' +
                     'Fiabilité R²: %{customdata[2]:.1f}%<br>' +
                     '<extra></extra>',
        customdata=list(zip(tendances, coefficients, fiabilites))
    ))
    
    # Ajouter des annotations pour montrer la tendance (flèches)
    for i, (cat, pred) in enumerate(predictions.items()):
        # Icône selon la tendance
        if pred['tendance'] == 'croissante':
            icon = "↗"
            color = COLORS['success']
        else:
            icon = "↘" 
            color = COLORS['secondary']  # rouge pour décroissante
            
        fig.add_annotation(
            x=i,
            y=pred['prediction_30j'] + max(predictions_30j) * 0.05,
            text=f"<b>{icon} {pred['fiabilite']:.0f}%</b>",
            showarrow=False,
            font=dict(size=12, color=color),
            bgcolor='white',
            bordercolor=color,
            borderwidth=1
        )
    
    fig.update_layout(
        title=dict(
            text="Prédictions basées sur la Régression Linéaire ML",
            font=dict(size=14, color='#333333'),  # gris foncé
            x=0.5
        ),
        xaxis_title="Catégories de produits",
        yaxis_title="Chiffre d'affaires prédit (30 jours)",
        height=350,
        margin=dict(l=20, r=20, t=60, b=40),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(
            gridcolor='rgba(128,128,128,0.2)',
            showgrid=False,
            tickangle=-45
        ),
        yaxis=dict(
            gridcolor='rgba(128,128,128,0.2)',
            showgrid=True
        ),
        showlegend=False
    )
    
    return fig

def create_stock_status_chart(stock_data):
    """Créer un graphique en donut pour l'état du stock"""
    
    if not stock_data or sum(stock_data.values()) == 0:
        return create_empty_chart("Aucun produit enregistré")
    
    labels = list(stock_data.keys())
    values = list(stock_data.values())
    colors_map = {
        'En stock': COLORS['success'],
        'Stock faible': COLORS['warning'],
        'Rupture': COLORS['secondary']
    }
    colors = [colors_map.get(label, COLORS['info']) for label in labels]
    
    fig = go.Figure(data=[
        go.Pie(
            labels=labels,
            values=values,
            hole=0.6,
            marker=dict(
                colors=colors,
                line=dict(color='white', width=2)
            ),
            textinfo='label+value',
            textposition='outside',
            hovertemplate='<b>%{label}</b><br>%{value} produits<br>%{percent}<extra></extra>'
        )
    ])
    
    # Ajouter le total au centre
    total_products = sum(values)
    fig.add_annotation(
        text=f"<b>{total_products}</b><br>Produits",
        x=0.5,
        y=0.5,
        font=dict(size=20),
        showarrow=False
    )
    
    fig.update_layout(
        height=350,
        margin=dict(l=20, r=20, t=20, b=20),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        showlegend=True,
        legend=dict(
            orientation="v",
            yanchor="middle",
            y=0.5,
            xanchor="left",
            x=1.1
        )
    )
    
    return fig

def create_heatmap_sales(daily_data):
    """Créer une heatmap des ventes par jour et heure"""
    
    if daily_data.empty:
        return create_empty_chart("Aucune donnée disponible")
    
    # Préparer les données pour la heatmap
    daily_data['hour'] = daily_data['Date'].dt.hour
    daily_data['day'] = daily_data['Date'].dt.day_name()
    
    # Pivot pour créer la matrice
    heatmap_data = daily_data.pivot_table(
        values='Prix total',
        index='hour',
        columns='day',
        aggfunc='sum',
        fill_value=0
    )
    
    # Réordonner les jours
    days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    days_fr = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche']
    heatmap_data = heatmap_data.reindex(columns=[d for d in days_order if d in heatmap_data.columns])
    
    fig = go.Figure(data=go.Heatmap(
        z=heatmap_data.values,
        x=days_fr[:len(heatmap_data.columns)],
        y=heatmap_data.index,
        colorscale='Blues',
        hovertemplate='%{x}<br>%{y}h: %{z:,.0f} FCFA<extra></extra>'
    ))
    
    fig.update_layout(
        title="Répartition des ventes par jour et heure",
        xaxis_title="Jour de la semaine",
        yaxis_title="Heure",
        height=400,
        margin=dict(l=40, r=20, t=60, b=40)
    )
    
    return fig

def create_gauge_chart(value, title, max_value=100, unit="%"):
    """Créer un graphique de type jauge"""
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=value,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': title},
        delta={'reference': max_value * 0.8},
        gauge={
            'axis': {'range': [None, max_value]},
            'bar': {'color': COLORS['primary']},
            'steps': [
                {'range': [0, max_value * 0.5], 'color': "lightgray"},
                {'range': [max_value * 0.5, max_value * 0.8], 'color': "gray"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': max_value * 0.9
            }
        }
    ))
    
    fig.update_layout(
        height=250,
        margin=dict(l=20, r=20, t=40, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        font={'size': 16}
    )
    
    return fig

def create_empty_chart(message):
    """Créer un graphique vide avec un message"""
    
    fig = go.Figure()
    
    fig.add_annotation(
        text=message,
        xref="paper",
        yref="paper",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(size=16, color="gray")
    )
    
    fig.update_layout(
        xaxis={'visible': False},
        yaxis={'visible': False},
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        height=300,
        margin=dict(l=20, r=20, t=20, b=20)
    )
    
    return fig

def create_comparison_chart(current_period, previous_period, metric_name):
    """Créer un graphique de comparaison entre deux périodes"""
    
    categories = ['Période précédente', 'Période actuelle']
    values = [previous_period, current_period]
    
    change = ((current_period - previous_period) / previous_period * 100) if previous_period > 0 else 0
    color = COLORS['success'] if change >= 0 else COLORS['secondary']
    
    fig = go.Figure(data=[
        go.Bar(
            x=categories,
            y=values,
            marker_color=[COLORS['info'], color],
            text=[f'{val:,.0f}' for val in values],
            textposition='outside'
        )
    ])
    
    # Ajouter une ligne de changement
    fig.add_annotation(
        x=1,
        y=current_period,
        text=f"{'↑' if change >= 0 else '↓'} {abs(change):.1f}%",
        showarrow=False,
        yshift=20,
        font=dict(size=14, color=color, weight='bold')
    )
    
    fig.update_layout(
        title=metric_name,
        yaxis_title="Valeur",
        height=300,
        margin=dict(l=20, r=20, t=60, b=40),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        showlegend=False
    )
    
    return fig