import dash_html_components as html

def create_kpi_cards(kpis):
    """Créer les cartes KPI"""
    return html.Div([
        html.Div([
            # KPI 1 - CA Total
            html.Div([
                html.Div([
                    html.I(className="fas fa-coins fa-2x text-primary"),
                    html.Div([
                        html.H6("Chiffre d'Affaires Total", className="text-muted mb-0"),
                        html.H3(f"{int(kpis.get('chiffre_affaires_total', 0)):,} FCFA".replace(',', ' '), className="mb-0"),
                        html.Small("Depuis le début", className="text-muted")
                    ], className="ms-3")
                ], className="d-flex align-items-center")
            ], className="col-md-3"),
            
            # KPI 2 - Ventes aujourd'hui
            html.Div([
                html.Div([
                    html.I(className="fas fa-shopping-cart fa-2x text-success"),
                    html.Div([
                        html.H6("Ventes Récentes (7j)", className="text-muted mb-0"),
                        html.H3(f"{kpis.get('ventes_aujourd_hui', 0)}", className="mb-0"),
                        html.Small(f"{int(kpis.get('ca_aujourd_hui', 0)):,} FCFA de CA".replace(',', ' '), className="text-muted")
                    ], className="ms-3")
                ], className="d-flex align-items-center")
            ], className="col-md-3"),
            
            # KPI 3 - Ventes ce mois
            html.Div([
                html.Div([
                    html.I(className="fas fa-calendar-alt fa-2x text-info"),
                    html.Div([
                        html.H6("Ventes ce Mois", className="text-muted mb-0"),
                        html.H3(f"{kpis.get('ventes_ce_mois', 0)}", className="mb-0"),
                        html.Small(f"{int(kpis.get('ca_ce_mois', 0)):,} FCFA de CA".replace(',', ' '), className="text-muted")
                    ], className="ms-3")
                ], className="d-flex align-items-center")
            ], className="col-md-3"),
            
            # KPI 4 - Panier moyen
            html.Div([
                html.Div([
                    html.I(className="fas fa-receipt fa-2x text-warning"),
                    html.Div([
                        html.H6("Panier Moyen", className="text-muted mb-0"),
                        html.H3(f"{int(kpis.get('panier_moyen', 0)):,} FCFA".replace(',', ' '), className="mb-0"),
                        html.Small("Par transaction", className="text-muted")
                    ], className="ms-3")
                ], className="d-flex align-items-center")
            ], className="col-md-3"),
        ], className="row mb-2"),
        
        # Deuxième ligne - Croissance
        html.Div([
            html.Div([
                html.Div([
                    html.I(className="fas fa-chart-line fa-2x text-danger"),
                    html.Div([
                        html.H6("Croissance Mensuelle", className="text-muted mb-0"),
                        html.H3([
                            f"{kpis.get('croissance_mensuelle', 0):.1f}%",
                            html.I(className="fas fa-arrow-down ms-2" if kpis.get('croissance_mensuelle', 0) < 0 else "fas fa-arrow-up ms-2")
                        ], className="mb-0"),
                        html.Small("vs mois dernier", className="text-muted")
                    ], className="ms-3")
                ], className="d-flex align-items-center")
            ], className="col-md-3"),
        ], className="row")
    ], className="container-fluid py-3 bg-white rounded shadow-sm mb-4")