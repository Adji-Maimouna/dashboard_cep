from dash import html, dcc

def create_sidebar():
    return html.Div([
        # Header de la sidebar
        html.Div([
            html.Div([
                html.H3("C.E.P", style={
                    'color': '#374151',
                    'margin': '0',
                    'fontWeight': '700',
                    'letterSpacing': '2px',
                    'fontSize': '1.5rem'
                }),
                html.P("Centre des Établissements Publics", style={
                    'color': '#374151',
                    'fontSize': '0.8rem',
                    'margin': '8px 0 0 0',
                    'lineHeight': '1.4',
                    'fontWeight': '400'
                })
            ], style={'textAlign': 'center'})
        ], className="sidebar-header"),
        
        html.Hr(style={
            'borderColor': 'rgba(255,255,255,0.1)',
            'margin': '0',
            'border': 'none',
            'borderTop': '1px solid rgba(255,255,255,0.1)'
        }),
        
        # Menu de navigation
        html.Div([
            dcc.Link([
                html.I(className="fas fa-users", style={
                    'marginRight': '12px', 
                    'width': '20px',
                    'fontSize': '1.1rem',
                    'textAlign': 'center'
                }),
                html.Span("Effectifs", style={'fontWeight': '500'})
            ], href="/effectif", className="sidebar-link", id="link-effectif"),
            
            dcc.Link([
                html.I(className="fas fa-money-bill-wave", style={
                    'marginRight': '12px', 
                    'width': '20px',
                    'fontSize': '1.1rem',
                    'textAlign': 'center'
                }),
                html.Span("Masses Salariales", style={'fontWeight': '500'})
            ], href="/salaire", className="sidebar-link", id="link-salaire"),
            
            dcc.Link([
                html.I(className="fas fa-calculator", style={
                    'marginRight': '12px', 
                    'width': '20px',
                    'fontSize': '1.1rem',
                    'textAlign': 'center'
                }),
                html.Span("Éléments Cumulés", style={'fontWeight': '500'})
            ], href="/cumul-salaire", className="sidebar-link", id="link-cumul"),
            
            dcc.Link([
                html.I(className="fas fa-chart-pie", style={
                    'marginRight': '12px', 
                    'width': '20px',
                    'fontSize': '1.1rem',
                    'textAlign': 'center'
                }),
                html.Span("Fixe vs Variable", style={'fontWeight': '500'})
            ], href="/fixe-variable", className="sidebar-link", id="link-fixe"),
            
            # Lien Accueil corrigé - utilise html.A au lieu de dcc.Link
            html.A([
                html.I(className="fas fa-home", style={
                    'marginRight': '12px', 
                    'width': '20px',
                    'fontSize': '1.1rem',
                    'textAlign': 'center'
                }),
                html.Span("Accueil", style={'fontWeight': '500'})
            ], href="http://localhost:9000", className="sidebar-link sidebar-link-home", id="link-home"),
        ], className="sidebar-menu"),
        
        # Footer de la sidebar
        html.Div([
            html.Hr(style={
                'borderColor': 'rgba(255,255,255,0.1)',
                'margin': '1.5rem 0',
                'border': 'none',
                'borderTop': '1px solid rgba(255,255,255,0.1)'
            }),
            
            # Copyright
            html.P([
                html.I(className="fas fa-copyright", style={
                    'marginRight': '5px',
                    'fontSize': '0.7rem',
                    'color': 'black'
                }),
                "2025 CEP Dashboard"
            ], style={
                'color': 'black',
                'fontSize': '0.7rem',
                'textAlign': 'center-left',
                'margin-left': '13px'
            }),
            
            # Status
            html.Div([
                html.Span(style={
                    'width': '8px',
                    'height': '8px',
                    'backgroundColor': 'whitesmoke',
                    'borderRadius': '50%',
                    'display': 'inline-block',
                    'marginRight': '6px',
                    'boxShadow': '0 0 10px rgba(16, 185, 129, 0.6)',
                    'animation': 'pulse 2s ease-in-out infinite'
                }),
            ], style={
                'textAlign': 'center',
                'marginTop': '0.75rem',
                'display': 'flex',
                'alignItems': 'center',
                'justifyContent': 'center'
            })
            
        ], style={
            'padding': '0 1rem 1.5rem 1rem',
            'marginTop': 'auto'
        })
        
    ], className="sidebar", style={
        'display': 'flex',
        'flexDirection': 'column'
    })