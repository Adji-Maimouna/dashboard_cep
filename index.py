from dash import html, dcc, Input, Output
from app import app
from components.sidebar import create_sidebar
from Pages import effectif, salaire, fixe_variable, details_fixe_variable
from dash import Input, Output

# Callback pour gérer l'activation du lien dans la sidebar
@app.callback(
    [Output("link-effectif", "className"),
     Output("link-salaire", "className"),
     Output("link-cumul", "className"),
     Output("link-fixe", "className"),
     Output("link-home", "className")],
    Input("url", "pathname")
)
def update_active_links(pathname):
    # Classe de base
    default_class = "sidebar-link"

    # Mapping route -> lien
    if pathname == "/salaire":
        return [default_class,
                default_class + " active",
                default_class,
                default_class,
                "sidebar-link sidebar-link-home"]
    elif pathname == "/cumul-salaire":
        return [default_class,
                default_class,
                default_class + " active",
                default_class,
                "sidebar-link sidebar-link-home"]
    elif pathname == "/fixe-variable":
        return [default_class,
                default_class,
                default_class,
                default_class + " active",
                "sidebar-link sidebar-link-home"]
    else:  # Accueil par défaut -> effectif
        return [default_class + " active",
                default_class,
                default_class,
                default_class,
                "sidebar-link sidebar-link-home"]

app.layout = html.Div([
    dcc.Location(id='url', refresh=False),
    
    # Navbar dynamique (titre change selon la page)
    html.Div([
        html.Div([
            html.Div([
                html.I(className="fas fa-chart-line", style={
                    'fontSize': '2rem',
                    'marginRight': '15px',
                    'color': '#374151'
                }),
                html.Div([
                    html.H1(id='page-title', className="header-title"),
                    html.P(id='page-subtitle', className="header-subtitle")
                ])
            ], className="header-content"),
            
            html.Div([
                html.Div([
                    html.I(className="fas fa-clock", style={'marginRight': '8px'}),
                    html.Span("Dernière mise à jour: Maintenant")
                ], className="update-badge")
            ], className="header-actions")
        ], className="header-container")
    ], className="navbar"),
    
    # Container avec sidebar + contenu
    html.Div([
        create_sidebar(),
        html.Div(id='page-content', className="main-content-wrapper")
    ])
])

# Callback pour changer le titre selon la page
@app.callback(
    [Output('page-title', 'children'),
     Output('page-subtitle', 'children'),
     Output('page-content', 'children')],
    Input('url', 'pathname')
)
def display_page(pathname):
    if pathname == '/salaire':
        return (
            "Dashboard Masses Salariales",
            "Analyse des masses salariales et parts contributives",
            salaire.layout
        )
    elif pathname == '/fixe-variable':
        return (
            "Dashboard Éléments fixes VS variables",
            "Analyse des éléments fixes et variables",
            details_fixe_variable.layout
        )
    elif  pathname == '/cumul-salaire':
        return (
           "Dashboard éléments cumulés du salaire",
            "Analyse des cumuls d'éléments fixes et variables ",
            fixe_variable.layout
        )
    else:  # Default: /effectif
        return (
            "Dashboard Ressources Humaines",
            "Analyse des effectifs et suivi familial",
            effectif.layout
        )

if __name__ == '__main__':
    app.run_server(debug=True)