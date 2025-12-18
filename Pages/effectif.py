import dash
from dash import html, dcc, dash_table, Input, Output, callback
import pandas as pd
from sqlalchemy import create_engine
import plotly.express as px
import plotly.graph_objects as go
from app import app 

# =============================
# Connexion à PostgreSQL
# =============================
USER = "postgres"
PASSWORD = "212002"
HOST = "localhost"
PORT = "5432"
DB = "dashboard_entrepot"
engine = create_engine(f"postgresql+psycopg2://{USER}:{PASSWORD}@{HOST}:{PORT}/{DB}")

# =============================
# Charger les données
# =============================
query = "SELECT * FROM vue_cube_effectif;"
df_eff= pd.read_sql(query, engine)

f_query = "Select * from cube_suivi_famille;"
df_fam= pd.read_sql(f_query, engine)

# Obtenir les années disponibles pour les filtres
annees_effectif = sorted(df_eff['annee_recrutement'].dropna().unique())
annees_famille = sorted(df_fam['annee_suivi'].dropna().unique())
toutes_annees = sorted(set(annees_effectif + annees_famille))

# obtenir les etablissements 
all_etablissements = sorted(df_eff['nom_etablissement'].dropna().unique())

# Définir les position qui comptent comme "actifs"
position_actives = [
    "ACTIVITE",
    "CONGE ANNUEL NON FONCTIONNAIRE",
    "CONGE MATERNITÉ NON FONCTIONNAIRE",
    "AUTRES SORTIES TEMPORAIRES AVEC éléments DE SALAIRE"
]
# Inclure les NULL comme actifs 
df_effectif = df_eff[
    (df_eff['position'].isin(position_actives)) |
    (df_eff['position'].isna())
]

# Filtrer df_fam pour ne garder que les agents présents dans df_effectif
matricules_actifs = df_effectif['matricule'].unique()
df_famille = df_fam[df_fam['matricule'].isin(matricules_actifs)]

# =============================
# Configuration des couleurs 
# =============================
COLORS = {
    'primary': '#3b82f6',         # Bleu professionnel
    'secondary': '#1e40af',       # Bleu plus foncé
    'success': '#10b981',         # Vert émeraude
    'warning': '#f59e0b',         # Orange amber
    'danger': "#827eed",          # violet moderne
    'info': '#14b8a6',           # Teal
    'dark': '#374151',           # Gris foncé
    'light': '#f9fafb',          # Gris très clair
    'gradient_primary': 'linear-gradient(135deg, #1e40af 0%, #3b82f6 100%)',
    'gradient_secondary': 'linear-gradient(135deg, #047857 0%, #10b981 100%)',
    'gradient_success': 'linear-gradient(135deg, #0f766e 0%, #14b8a6 100%)',
    'card_shadow': '0 2px 8px rgba(0,0,0,0.08)',
    'card_shadow_hover': '0 8px 24px rgba(0,0,0,0.12)'
}

# Palette pour les graphiques
CHART_COLORS = [
    '#3b82f6',  # Bleu principal
    '#10b981',  # Vert émeraude
    "#3b82f6",  # bleu
    '#ef4444',  # Rouge
    '#8b5cf6',  # Violet
    '#14b8a6',  # Turquoise
    "#FDF519",  # jaune
    '#06b6d4'   # Cyan
]
# =============================
# Layout principal
# =============================
layout = html.Div([
    
    # Contrôles/Filtres
    html.Div([
        html.Div([
            # Filtre établissement
            html.Div([
                html.Div([
                    html.I(className="fas fa-building", style={
                        'marginRight': '8px', 
                        'color': COLORS['primary']
                    }),
                    html.Label("Etablissement", className="filter-label")
                ], className="filter-header"),
                dcc.Dropdown(
                    id='effectif-filtre-etablissement',
                    options=[{'label': 'Tous les etablissements', 'value': 'all'}] + 
                            [{'label': str(etab), 'value': etab} for etab in all_etablissements],
                    value='all',
                    className='custom-dropdown',
                    style={'zIndex': 1000}
                )
            ], className="filter-card", style={'zIndex': 1000}),
            
            # Filtre année
            html.Div([
                html.Div([
                    html.I(className="fas fa-calendar-alt", style={
                        'marginRight': '8px', 
                        'color': COLORS['primary']
                    }),
                    html.Label("Période d'analyse", className="filter-label")
                ], className="filter-header"),
                dcc.Dropdown(
                    id='effectif-filtre-annee',
                    options=[{'label': 'Toutes les années', 'value': 'all'}] + 
                            [{'label': str(annee), 'value': annee} for annee in toutes_annees],
                    value='all',
                    className='custom-dropdown',
                    style={'zIndex': 1000}
                )
            ], className="filter-card", style={'zIndex': 1000}),
            
            # Filtre type de données
            html.Div([
                html.Div([
                    html.I(className="fas fa-layer-group", style={
                        'marginRight': '8px', 
                        'color': COLORS['success']
                    }),
                    html.Label("Type de données", className="filter-label")
                ], className="filter-header"),
                dcc.RadioItems(
                    id='effectif-type-donnees',
                    options=[
                        {'label': ' Effectifs', 'value': 'effectif'},
                        {'label': ' Famille', 'value': 'famille'},
                        {'label': ' Tout', 'value': 'both'}
                    ],
                    value='both',
                    className='custom-radio',
                    inline=True
                )
            ], className="filter-card")
            
        ], className="filters-container")
    ], className="controls-section", style={'position': 'relative', 'zIndex': 1000}),
    
    # Contenu principal
    html.Div([
        # Section des KPIs
        html.Div(id='effectif-kpis-section', className="kpis-section"),
        
        # Section des graphiques
        html.Div(id='effectif-charts-section', className="charts-section")
        
    ], className="main-content"),
    
], className="app-layout")

# =============================
# Fonctions utilitaires
# =============================
def filter_data(df_input, annee_selectionnee, colonne_annee, etablissement):
    if annee_selectionnee == 'all' and etablissement == 'all':
        return df_input
    elif annee_selectionnee != 'all' and etablissement == 'all':
        return df_input[df_input[colonne_annee] == annee_selectionnee]
    elif annee_selectionnee == 'all' and etablissement != 'all': 
        return df_input[df_input['nom_etablissement'] == etablissement]
    else:
        return df_input[
            (df_input[colonne_annee] == annee_selectionnee) &
            (df_input['nom_etablissement'] == etablissement)
        ]


def create_kpi_card(title, value, icon, color, trend=None):
   
    # Fonction corrigée pour créer des KPI cards avec un affichage uniforme
    
    return html.Div([
        html.Div([
            html.Div([
                html.I(className=f"fas fa-{icon}"),
                html.Div([
                    html.H3(str(value), className="kpi-value"),
                    html.P(title, className="kpi-title")
                ], className="kpi-content")
            ], className="kpi-inner")
        ], className="kpi-body")
    ], className=f"kpi-card kpi-{color}")

def enhance_chart(fig, title):
    fig.update_layout(
        title={
            'text': title,
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 18, 'family': 'Inter', 'weight': 600, 'color': '#374151'},
            'y': 0.95
        },
        font={'family': 'Inter', 'size': 12, 'color': '#374151'},
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=20, r=20, t=100, b=20),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5,
            font=dict(color='#374151')
        )
    )
    
    # Mise à jour des couleurs des axes
    fig.update_xaxes(
        gridcolor='#e5e7eb',
        tickfont=dict(color='#6b7280')
    )
    fig.update_yaxes(
        gridcolor='#e5e7eb',
        tickfont=dict(color='#6b7280')
    )
    
    return fig

# =============================
# Callbacks
# =============================
@app.callback(
    [Output('effectif-kpis-section', 'children'),
     Output('effectif-charts-section', 'children')],
    [Input('effectif-filtre-etablissement','value'),
     Input('effectif-filtre-annee', 'value'),
     Input('effectif-type-donnees', 'value')]
)
def update_dashboard(etablissement,annee_selectionnee, type_donnees):
    
    # Filtrer les données
    if type_donnees in ['effectif', 'both']:
        df_effectif_filtre = filter_data(df_effectif, annee_selectionnee, 'annee_recrutement',etablissement)
    
    if type_donnees in ['famille', 'both']:
        df_famille_filtre = filter_data(df_famille, annee_selectionnee, 'annee_suivi',etablissement)
    
    # KPIs
    kpis = []
    charts = []
    
    if type_donnees == 'effectif' or type_donnees == 'both':
        df_effectif_actifs = df_effectif_filtre

        total_agent = len(df_effectif_actifs)    
        nombre_services = df_effectif_filtre['nom_service'].nunique()
        nombre_direction = df_effectif_filtre['direction'].nunique()
        
        kpis.extend([
            create_kpi_card("Total Agents (recrutés)", total_agent, "users", "primary"),
            create_kpi_card("Directions", nombre_direction, "building", "success"),
            create_kpi_card("Services", nombre_services, "sitemap", "warning")
        ])
        
        # Graphiques effectifs 
        
        # Répartition par sexe
        effectif_selon_sexe = df_effectif_actifs['sexe'].value_counts().reset_index(name='Total_Agents')
        sexe_fig = px.pie(effectif_selon_sexe, values='Total_Agents', names='sexe',
                          color_discrete_sequence=CHART_COLORS)
        sexe_fig = enhance_chart(sexe_fig, "Répartition par Sexe")
        
        # Répartition par âge
        effectif_selon_age = df_effectif_actifs['tranche_age'].value_counts().reset_index(name="Total_Agents")
        age_fig = px.bar(effectif_selon_age, y='Total_Agents', x='tranche_age', 
                         color_discrete_sequence=[CHART_COLORS[2:]])
        age_fig = enhance_chart(age_fig, "Répartition par Âge")
        age_fig.update_traces(showlegend=False)
        
        # Répartition par position
        effectif_selon_pos = df_effectif_actifs['position'].value_counts().reset_index(name="Total_Agents")
        pos_fig = px.bar(effectif_selon_pos, x='position', y='Total_Agents',
                         color_discrete_sequence=[CHART_COLORS[1:]])
        pos_fig = enhance_chart(pos_fig, "Répartition par Position")
        pos_fig.update_xaxes(tickangle=-45)
        pos_fig.update_traces(showlegend=False)
        
        # Répartition par ancienneté
        effectif_selon_anc = df_effectif_actifs['tranche_anciennete'].value_counts().reset_index(name="Total_Agents")
        anc_fig = px.pie(effectif_selon_anc, values='Total_Agents', names='tranche_anciennete',
                         color_discrete_sequence=CHART_COLORS[2:])
        anc_fig = enhance_chart(anc_fig, "Répartition par Ancienneté")

        # Répartition par statut_fonct
        effectif_selon_fonc = df_effectif_actifs['statut_fonct'].value_counts().reset_index(name="Total_Agents")
        fonc_fig = px.bar(effectif_selon_fonc, x='statut_fonct', y='Total_Agents',
                         color_discrete_sequence=[CHART_COLORS[1:]])
        fonc_fig = enhance_chart(fonc_fig, "Répartition par Statut (FONCTIONNAIRE/NON FONCTIONNAIRE)")
        fonc_fig.update_xaxes(tickangle=-45)
        fonc_fig.update_traces(showlegend=False)
        
        # Répartition par statut_cadre
        effectif_selon_cadre = df_effectif_actifs['statut_cadre'].value_counts().reset_index(name="Total_Agents")
        cadre_fig = px.bar(effectif_selon_cadre, x='statut_cadre', y='Total_Agents',
                         color_discrete_sequence=[CHART_COLORS[1:]])
        cadre_fig = enhance_chart(cadre_fig, "Répartition par Niveau (CADRE/NON CADRE)")
        cadre_fig.update_xaxes(tickangle=-45)
        cadre_fig.update_traces(showlegend=False)

        charts.extend([
            html.Div([
                html.Div([dcc.Graph(figure=sexe_fig)], className="chart-card"),
                html.Div([dcc.Graph(figure=age_fig)], className="chart-card")
            ], className="charts-row"),
            html.Div([
                html.Div([dcc.Graph(figure=pos_fig)], className="chart-card"),
                html.Div([dcc.Graph(figure=anc_fig)], className="chart-card"),
            ], className="charts-row"),
            html.Div([
                html.Div([dcc.Graph(figure=fonc_fig)], className="chart-card"),
                html.Div([dcc.Graph(figure=cadre_fig)], className="chart-card")
            ], className="charts-row")
        ])
    
    if type_donnees == 'famille' or type_donnees == 'both':
        if type_donnees == 'famille':
            total_agents_famille = len(df_famille_filtre)
            kpis.append(create_kpi_card("Suivi Familial", total_agents_famille, "heart", "info"))
        
        # Graphiques famille
        effectif_selon_matrimoniale = df_famille_filtre[['situation_detaillee','sexe']].value_counts().reset_index(name='Total_Agents')
        matrimoniale_fig = px.bar(effectif_selon_matrimoniale, x='situation_detaillee', y='Total_Agents',
                                  color='sexe', color_discrete_sequence=CHART_COLORS[:2])
        matrimoniale_fig = enhance_chart(matrimoniale_fig, "Situation Matrimoniale")
        matrimoniale_fig.update_xaxes(tickangle=-45)
        
        effectif_selon_enfants = df_famille_filtre['categorie_enfants'].value_counts().reset_index(name='Total_Agents')
        enfants_fig = px.pie(effectif_selon_enfants, values='Total_Agents', names='categorie_enfants',
                             color_discrete_sequence=CHART_COLORS[2:])
        enfants_fig = enhance_chart(enfants_fig, "Nombre d'Enfants")
        
        charts.append(
            html.Div([
                html.Div([dcc.Graph(figure=enfants_fig)], className="chart-card"),
                html.Div([dcc.Graph(figure=matrimoniale_fig)], className="chart-card")
            ], className="charts-row")
        )
    
    # Retourner les KPIs et graphiques
    kpis_section = html.Div(kpis, className="kpis-grid")
    charts_section = html.Div(charts, className="charts-container")
    
    return kpis_section, charts_section