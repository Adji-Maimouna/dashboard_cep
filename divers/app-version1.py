import dash
from dash import html, dcc, dash_table
import pandas as pd
from sqlalchemy import create_engine
import plotly.express as px

# =============================
# Connexion à PostgreSQL
# =============================
USER = "postgres"
PASSWORD = "212002"
HOST = "localhost"
PORT = "5432"
DB = "dashboard_db"
engine = create_engine(f"postgresql+psycopg2://{USER}:{PASSWORD}@{HOST}:{PORT}/{DB}")

# =============================
# Charger les données
# =============================
query = "SELECT * FROM vue_cube_effectif where nom_etablissement = 'VILLE DE DAKAR';"
df = pd.read_sql(query, engine)
f_query = "Select * from cube_suivi_famille;"
df_famille = pd.read_sql(f_query,engine)

# =============================
# Calculs initiaux
# =============================
effectif_selon_sexe = df['sexe'].value_counts().reset_index(name='Total_Agents')
sexe_fig = px.pie(effectif_selon_sexe, values='Total_Agents', names='sexe',
                  title="Répartition des agents par sexe")

nombre_services = df['nom_service'].nunique()
nombre_direction = df['direction'].nunique()
total_agent = len(df)

# Calcul et graphes
effectif_selon_pos = df['positions'].value_counts().reset_index(name="Total_Agents")
pos_fig = px.bar(effectif_selon_pos, x='positions', y='Total_Agents',
                 color='positions', title='Repartion par Position')

effectif_selon_anc = df['tranche_anciennete'].value_counts().reset_index(name="Total_Agents")
anc_fig = px.pie(effectif_selon_anc, values='Total_Agents', names='tranche_anciennete', 
                 title="Repartition selon l'ancienneté")

effectif_selon_age = df['tranche_age'].value_counts().reset_index(name="Total_Agents")
age_fig = px.bar(effectif_selon_age, y='Total_Agents', x='tranche_age', color='tranche_age',
                 title="Repartition selon l'âge")

effectfif_selon_matrimoniale = df_famille[['situation_detaillee','sexe']].value_counts().reset_index(name='Total_Agents')
matrimoniale_fig = px.bar(effectfif_selon_matrimoniale,x='situation_detaillee',y='Total_Agents',color='sexe', title='Repartition selon la situation matrimoniale')

effectif_selon_enfants = df_famille['categorie_enfants'].value_counts().reset_index(name='Total_Agents')
enfants_fig = px.pie(effectif_selon_enfants,values='Total_Agents',names='categorie_enfants',color='categorie_enfants',title="Repartition selon le nombre d'enfants")


pos_fig.update_xaxes(tickangle=-45)

# Amélioration des graphiques avec des couleurs 
color_palette = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b']

sexe_fig.update_traces(marker=dict(colors=color_palette))
sexe_fig.update_layout(title_x=0.5, font_size=12)

anc_fig.update_traces(marker=dict(colors=color_palette))
anc_fig.update_layout(title_x=0.5, font_size=12)

pos_fig.update_layout(title_x=0.5, font_size=12, showlegend=False)
age_fig.update_layout(title_x=0.5, font_size=12, showlegend=False)

matrimoniale_fig.update_layout(title_x=0.5, font_size=12, showlegend=False)

enfants_fig.update_traces(marker=dict(colors=color_palette))
enfants_fig.update_layout(title_x=0.5, font_size=12)
# =============================
# Styles CSS 
# =============================
styles = {
    'container': {
        'fontFamily': 'Arial, sans-serif',
        'margin': '20px',
        'backgroundColor': '#f8f9fa'
    },
    'header': {
        'textAlign': 'center',
        'color': '#2c3e50',
        'marginBottom': '30px',
        'padding': '20px',
        'backgroundColor': 'white',
        'borderRadius': '10px',
        'boxShadow': '0 2px 4px rgba(0,0,0,0.1)'
    },
    'stats_container': {
        'display': 'flex',
        'justifyContent': 'space-around',
        'marginBottom': '30px',
        'flexWrap': 'wrap'
    },
    'stat_card': {
        'backgroundColor': 'white',
        'padding': '20px',
        'borderRadius': '10px',
        'boxShadow': '0 2px 4px rgba(0,0,0,0.1)',
        'textAlign': 'center',
        'margin': '10px',
        'minWidth': '150px',
        'borderLeft': '4px solid #3498db'
    },
    'stat_number': {
        'fontSize': '32px',
        'fontWeight': 'bold',
        'color': '#2c3e50',
        'margin': '0'
    },
    'stat_label': {
        'fontSize': '14px',
        'color': '#7f8c8d',
        'margin': '5px 0 0 0'
    },
    'chart_container': {
        'display': 'grid',
        'gridTemplateColumns': 'repeat(auto-fit, minmax(500px, 1fr))',
        'gap': '20px',
        'marginBottom': '20px'
    },
    'chart_card': {
        'backgroundColor': 'white',
        'padding': '20px',
        'borderRadius': '10px',
        'boxShadow': '0 2px 4px rgba(0,0,0,0.1)'
    }
}

# =============================
# Création de l'app Dash
# =============================
app = dash.Dash(__name__)

app.layout = html.Div([
    # Header
    html.Div([
        html.H1("📊 Dashboard Effectifs - Ville de Dakar", style=styles['header'])
    ]),
    
    # Statistiques principales
    html.Div([
        html.Div([
            html.H2(str(total_agent), style=styles['stat_number']),
            html.P("Total Agents", style=styles['stat_label'])
        ], style={**styles['stat_card'], 'borderLeftColor': '#27ae60'}),

        html.Div([
            html.H2(str(nombre_direction), style=styles['stat_number']),
            html.P("Total Directions", style=styles['stat_label'])
        ], style={**styles['stat_card'], 'borderLeftColor': '#e74c3c'}),

         html.Div([
            html.H2(str(nombre_services), style=styles['stat_number']),
            html.P("Total Services", style=styles['stat_label'])
        ], style={**styles['stat_card'], 'borderLeftColor': '#f39c12'}),        
    ], style=styles['stats_container']),

    
    # Graphiques
    html.Div([
        html.Div([
            dcc.Graph(id='graphe_effectif_sexe', figure=sexe_fig)
        ], style=styles['chart_card']),
        
        html.Div([
            dcc.Graph(id='graphe_ages', figure=age_fig)
        ], style=styles['chart_card'])
    ], style=styles['chart_container']),
    
    html.Div([
        
        html.Div([
            dcc.Graph(id='graphe_effectif_positions', figure=pos_fig)
        ], style=styles['chart_card']),
        html.Div([
            dcc.Graph(id="graph-anciennete", figure=anc_fig)
        ], style=styles['chart_card']),
        
    ], style=styles['chart_container']),
     html.Div([
        html.Div([
            dcc.Graph(id='graphe_effectif_enfants', figure=enfants_fig)
        ], style=styles['chart_card']),
        html.Div([
            dcc.Graph(id='graphe_effectif_matrimoniale', figure=matrimoniale_fig)
        ], style=styles['chart_card']),
        
    ], style=styles['chart_container'])
        
], style=styles['container'])

if __name__ == "__main__":
    app.run_server(debug=True)