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
query = "SELECT * FROM cube_details_fixe_variable;"

f_query = "SELECT * FROM vue_cube_effectif;"

df_salaire = pd.read_sql(query, engine)

df_eff = pd.read_sql(f_query,engine)

# =============================
# Obtenir les mois et années disponibles pour les filtres
# =============================

# Créer le dictionnaire de correspondance
dict_mois = {
    1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril", 
    5: "Mai", 6: "Juin", 7: "Juillet", 8: "Août", 
    9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre"
}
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


# Ajouter une nouvelle colonne avec les noms des mois
df_salaire['nom_mois'] = df_salaire['mois'].map(dict_mois)

annees_salaire = sorted(df_salaire['annee'].dropna().unique())

mois_salaire = df_salaire['nom_mois'].dropna().unique()

# obtenir les etablissements 
all_etablissements = sorted(df_eff['nom_etablissement'].dropna().unique())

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
import plotly.express as px

import plotly.express as px

CHART_COLORS = (
    px.colors.qualitative.Plotly +
    px.colors.qualitative.D3 +
    px.colors.qualitative.Set1 +
    px.colors.qualitative.Set2 +
    px.colors.qualitative.Dark24 +
    px.colors.qualitative.Light24 +
    px.colors.qualitative.Pastel1 +
    px.colors.qualitative.Pastel2 +
    px.colors.qualitative.Bold
)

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
                    id='detail-filtre-etablissement',
                    options=[{'label': 'Tous les etablissements', 'value': 'all'}] + 
                            [{'label': str(etab), 'value': etab} for etab in all_etablissements],
                    value='all',
                    className='custom-dropdown',
                    style={'zIndex': 1000}
                )
            ], className="filter-card", style={'zIndex': 1000}),
            
            # Filtre mois
            html.Div([
                html.Div([
                    html.I(className="fas fa-calendar-alt", style={
                        'marginRight': '8px', 
                        'color': COLORS['primary']
                    }),
                    html.Label("Mois d'analyse", className="filter-label")
                ], className="filter-header"),
                dcc.Dropdown(
                    id='detail-filtre-mois',
                    options=[{'label': 'Tous les mois', 'value': 'all'}] + 
                            [{'label': str(mois), 'value': mois} for mois in mois_salaire],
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
                    html.Label("Année d'analyse", className="filter-label")
                ], className="filter-header"),
                dcc.Dropdown(
                    id='detail-filtre-annee',
                    options=[{'label': 'Toutes les années', 'value': 'all'}] + 
                            [{'label': str(annee), 'value': annee} for annee in annees_salaire],
                    value='all',
                    className='custom-dropdown',
                    style={'zIndex': 1000}
                )
            ], className="filter-card", style={'zIndex': 1000}),
        ], className="filters-container")
    ], className="controls-section", style={'position': 'relative', 'zIndex': 1000}),
    
    # Contenu principal
    html.Div([
        # Section des KPIs
        html.Div(id='detail-kpis-section', className="kpis-section"),
        
        # Section des graphiques
        html.Div(id='detail-charts-section', className="charts-section")
        
    ], className="main-content"),
    
], className="app-layout")


# =============================
# Fonctions utilitaires
# =============================
def filter_data(df_input, annee_selectionnee='all', mois_selectionne='all', etablissement='all'):
    df_filtered = df_input.copy()

    if annee_selectionnee != 'all':
        df_filtered = df_filtered[df_filtered['annee'] == annee_selectionnee]

    if mois_selectionne != 'all':
        df_filtered = df_filtered[df_filtered['nom_mois'] == mois_selectionne]

    if etablissement != 'all':
        df_filtered = df_filtered[df_filtered['nom_etablissement'] == etablissement]
    else:
        # Sinon on agrège sur tous les établissements
        df_filtered = df_filtered.groupby(['annee','nom_mois','nature','sens','libelle_poste']).agg({
            'total_gain': 'sum',
            'total_retenue': 'sum',
        }).reset_index()

    return df_filtered

def create_kpi_card(title, value, icon, color, trend=None):
    
    # Fonction corrigée pour créer des KPI cards avec un affichage uniforme

    return html.Div([
        html.Div([
            html.Div([
                html.I(className=f"fas fa-{icon} kpi-icon"),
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
    [Output('detail-kpis-section', 'children'),
     Output('detail-charts-section', 'children')],
    [Input('detail-filtre-etablissement','value'),
     Input('detail-filtre-mois', 'value'),
     Input('detail-filtre-annee', 'value')]
)

def update_dashboard(etablissement,mois_selectionne, annee_selectionnee):
    # Filtrer les données
    df_filtre = filter_data(df_salaire, annee_selectionnee, mois_selectionne,etablissement)
    df_effec = df_effectif
    # KPIs
    kpis = []
    charts = []
    
    # les statistiques de l'etablissement
    if etablissement !='all':
        df_effect = df_effec[df_effec['nom_etablissement'] == etablissement]
        total_agent = len(df_effect)
        nombre_services = df_effect['nom_service'].nunique()
        nombre_direction = df_effect['direction'].nunique()
    
        # creation des kpi card
        kpis.extend([
            create_kpi_card("Total Agents(actifs)", total_agent, "users", "primary"),
            create_kpi_card("Directions", nombre_direction, "building", "success"),
            create_kpi_card("Services", nombre_services, "sitemap", "warning")
        ])
    else: 

        total_agent = len(df_effec)
        nombre_services = df_effec['nom_service'].nunique()
        nombre_direction = df_effec['direction'].nunique()
    
        # creation des kpi card
        kpis.extend([
            create_kpi_card("Total Agents(actifs)", total_agent, "users", "primary"),
            create_kpi_card("Directions", nombre_direction, "building", "success"),
            create_kpi_card("Services", nombre_services, "sitemap", "warning")
        ])

    
     # ========== LIMITER AUX TOP 20 libelles poste
    def top_n(df, col, n=20):
        df_sorted = df.groupby("libelle_poste")[col].sum().reset_index()
        top_postes = df_sorted.nlargest(n, col)["libelle_poste"]
        return df[df["libelle_poste"].isin(top_postes)]

    # FIXE GAIN
    df_gain_fixe = df_filtre[(df_filtre['nature']=='FIXE') & (df_filtre['sens']=='GAIN')]
    if etablissement == "all":
        df_gain_fixe = top_n(df_gain_fixe, "total_gain", 20)

    total_fixe_gain_fig = px.bar(
        df_gain_fixe,
        y='total_gain',
        x='libelle_poste',
        color='nom_mois',
        barmode='group',
        color_discrete_sequence=CHART_COLORS
    )
    total_fixe_gain_fig = enhance_chart(total_fixe_gain_fig, "Répartition des éléments fixes (gains) - Top 20")

    # VARIABLE GAIN
    df_gain_variable = df_filtre[(df_filtre['nature']=='VARIABLE') & (df_filtre['sens']=='GAIN')]
    if etablissement == "all":
        df_gain_variable = top_n(df_gain_variable, "total_gain", 20)

    total_variable_gain_fig = px.bar(
        df_gain_variable,
        y='total_gain',
        x='libelle_poste',
        color='nom_mois',
        barmode='group',
        color_discrete_sequence=CHART_COLORS
    )
    total_variable_gain_fig = enhance_chart(total_variable_gain_fig, "Répartition des éléments variables (gains) - Top 20")

    df_fixe_retenue = df_filtre[(df_filtre['nature']=='FIXE') & (df_filtre['sens']=='RETENUE')]
    if etablissement == "all":
       df_fixe_retenue = top_n(df_fixe_retenue,"total_retenue",20)

    total_fixe_retenue_fig = px.bar(
        df_fixe_retenue,
        y='total_retenue',
        x='libelle_poste',
        color='nom_mois',
        barmode='group',
        color_discrete_sequence=CHART_COLORS
    )
    total_fixe_retenue_fig = enhance_chart(total_fixe_retenue_fig, 'Repartition des éléments fixes (Retenue) selon les mois')

    df_variable_retenue = df_filtre[(df_filtre['nature']=='VARIABLE') & (df_filtre['sens']=='RETENUE')]
    if etablissement == "all":
       df_variable_retenue = top_n(df_variable_retenue,"total_retenue",20)

    total_variable_retenue_fig = px.bar(
        df_variable_retenue,
        y='total_retenue',
        x='libelle_poste',
        color='nom_mois',
        barmode='group',
        color_discrete_sequence=CHART_COLORS
    )
    total_variable_retenue_fig = enhance_chart(total_variable_retenue_fig, 'Repartition des éléments variables (Retenue) selon les mois')


    charts.extend([
            html.Div([
                html.Div([dcc.Graph(figure=total_fixe_gain_fig)], className="chart-card"),     
            ], className="charts-row"),
             html.Div([
                html.Div([dcc.Graph(figure=total_variable_gain_fig)], className="chart-card"),        
            ], className="charts-row"),
              html.Div([
                html.Div([dcc.Graph(figure=total_fixe_retenue_fig)], className="chart-card"),        
            ], className="charts-row"),
              html.Div([
                html.Div([dcc.Graph(figure=total_variable_retenue_fig)], className="chart-card"),        
            ], className="charts-row")
        ])
    
    # Retourner les KPIs et graphiques
    kpis_section = html.Div(kpis, className="kpis-grid")
    charts_section = html.Div(charts, className="charts-container")
    
    return kpis_section, charts_section





