# IMPORTATION LIBRAIRIES
import dash
from dash import html, callback
from dash import dcc, dash_table
import pandas as pd
import numpy as np
from database.connectDB import engine, SessionLocal
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go
import dash_mantine_components as dmc
from dash.dependencies import Input, Output
from dash_iconify import DashIconify
from plotly.subplots import make_subplots
from pages.fonctionDef import create_metric_card, create_metric_card2, create_metric_card3, create_metric_card4
from prophet import Prophet
from prophet.diagnostics import cross_validation
from prophet.utilities import regressor_coefficients

#session = SessionLocal()

try:
    #df_st_sp = pd.read_sql_table("ST_tecno_SP_data", con= engine)
    df_st_sp = pd.read_sql_query("SELECT City, Products, Categories, SERIES, Weeks, Date, Months, Years, Purchased_Qty, Prices_usd FROM ST_tecno_SP_data WHERE Purchased_Qty > 0", con= engine)

    # df = pd.read_sql("SELECT * FROM SD_tecno_FP_data", con = session.bind)

    # Traitement des valeurs manquantes
    st_data_sp = df_st_sp.dropna(subset="Purchased_Qty")


finally:
    print("Data loaded successfully")


##########################################
### OTHERS CODE
###############

# Recuperation du Mois et l'annee en cours dans une date
annee = datetime.now().year
annee_str = str(annee)
mois  = datetime.now().month
mois_str = str(mois)

# Convertir en date
st_data_sp["Date"] = pd.to_datetime(st_data_sp["Date"], errors="coerce")




###########################
###### GRAPHIC ############
###########################

#######################
# A. Annual Situation
##############
# 1. Graphic ST for SP
st_sp_year = st_data_sp.groupby("Years", as_index= False)["Purchased_Qty"].sum()
st_sp_year_fig = px.line(st_sp_year, x="Years", y="Purchased_Qty", text= "Purchased_Qty", title="SELL THROUGH FOR SP")
st_sp_year_fig.update_traces(textposition = 'top center')
st_sp_year_fig.update_layout(
    margin = dict(l=10, r=10, t=30, b=10),
    paper_bgcolor = '#F8F9FA', # Rend le fond du graphique transparent
    #plot_bgcolor = 'rgba(0,0,0,0)' # Rend le fond de la grille transarent 
    width = 1180,
    height = 300   
    )


#############################################################
#############################################
# Style commun pour vos "boites" (Paper)
style_boite = {
    "height": "100%", 
    "width": "100%", 
    "display": "flex", 
    "alignItems": "center", 
    "justifyContent": "center",
    "borderRadius": "16px"
}

################################
#### CORPS DU PROGRAMME

def layout():
    return dmc.Container(
        fluid= True, 
        children=[

              
        dmc.Title("ST SMART PHONE", order= 1, style={"marginTop": 20}), # order = 1, correspond a H1
        html.Hr(),

        # Un espaceur vertical pour aerer (optionnel mais tres propre avec Mantine)
        dmc.Space(h= "xl"),
        

        ###############################
        ## YEARLY SITUATION
        ###############################
        dmc.Title("I. YEARLY SITUATION", order= 3, style={"marginBottom": 15}),

        dmc.Grid(
            gutter= "md", # Remplace className = "g-1"
            styles= {
                "backgroundColor" : "#F8F9FA",
                "borderRadius" : "8px",
                "padding" : "10px",
                "boxShadow": "0px 1px 3px rgba(0, 0, 0, 0.05)" # Optionnel pour embellir
            },

            children = [
                dmc.GridCol(
                    span = 12,
                    children= dmc.Paper(dcc.Graph(figure= st_sp_year_fig), withBorder= True, p= "md", style={**style_boite, "height": "300px"})
                )
            ]
        ),

        html.Br(),
        html.Br(),

        # Selecteur des dates
        dmc.Title("Date Selector", order= 5, style={"marginBottom": 15}),
        dcc.DatePickerRange(
            id = "date-picker-st-sp",
            start_date= st_data_sp["Date"].min(),
            end_date= st_data_sp["Date"].max(),
            display_format = "YYYY-MM-DD",
        ),
        

        html.Br(),
        
        dmc.Grid(
            gutter = "xs",
            children = [
                dmc.GridCol(
                    span = 3,
                    children = dmc.Paper(
                        children= [
                            dmc.Text("Total Purchase (Pcs)", c= "dimmed", size="sm"),
                            dmc.Text(id="metric-achat", size= "xl", fw=700),
                        ], withBorder= True,
                        p= "md",
                        shadow= "xs",
                    )
                ),

                dmc.GridCol(
                    span = 3,
                    children= dmc.Paper(
                        children=[
                            dmc.Text(
                                "Revenue ($)",
                                c= "dimmed",
                                size= "sm"
                            ),

                            dmc.Text(id="metric-revenu", size="xl", fw=700),
                        ], withBorder= True, p= "md", shadow= "xs"
                    ),
                ),

                dmc.GridCol(
                    span = 3,
                    children= dmc.Paper(
                        children= [
                            dmc.Text("Best Week", c="dimmed", size= "sm"),
                            dmc.Text(id= "metric-bestWeek", size="xl", fw=700),
                        ], withBorder= True, p= "md", shadow= "xs",
                    ),
                ),

                dmc.GridCol(
                    span = 3, 
                    children= dmc.Paper(
                        children= [
                            dmc.Text("Worst Week", c="dimmed", size= "sm"),
                            dmc.Text(id="metric-badWeek", size="xl", fw=700),
                        ], withBorder= True, p= "md", shadow= "xs",
                    ),
                ),
            ]

        ),

        html.Br(),

        # Conteneurs pour les resultats filtres
        dmc.Title("Table Contents", order= 3, style={"textAlign": "left"}),
        dash_table.DataTable(
            id = 'mon-tableau',

            # Les colonnes sont définies une seule fois au chargement initial
            columns = [
                {"name": c, "id": c} for c in st_data_sp.columns
            ], page_size = 10,

            # Style optionnel pour s'assurer qu'il s'adapte bien dans la carte
            style_table={'overflowX': 'auto'}
        ),

        

        html.Br(),

        # Graphic Channel Bar et Pie
        dmc.Title("Channel Proportion", order= 5, style={"marginBottom": 15}),

        # -----Channel proportion ---
        dmc.Grid(

            gutter= "md",
            children= [
                # --- Colonne de gauche (Metric)--
                dmc.GridCol(
                    span = 3,
                    children= dmc.Grid(
                        gutter= "md",
                        children= [
                            # Calcul de la moyenn
                            dmc.GridCol(
                                span= 12,
                                children= dmc.Paper(
                                    children=[
                                        dmc.Text("Average", c="dimmed", size= "sm"),
                                        dmc.Text(id= "metric-average", size="xl", fw=700),
                                    ], withBorder= True, p= "md", shadow= "xs",
                                ),
                            ),

                            dmc.GridCol(
                                span= 12,
                                children= dmc.Paper(
                                    children=[
                                        dmc.Text("Median", c="dimmed", size= "sm"),
                                        dmc.Text(id= "metric-median", size="xl", fw=700),
                                    ], withBorder= True, p= "md", shadow= "xs",
                                ),
                            ),

                            dmc.GridCol(
                                span= 12,
                                children= dmc.Paper(
                                    children=[
                                        dmc.Text("Standard Deviation", c="dimmed", size= "sm"),
                                        dmc.Text(id= "metric-ecarTyp", size="xl", fw=700),
                                    ], withBorder= True, p= "md", shadow= "xs",
                                ),
                            ),

                            dmc.GridCol(
                                span= 12,
                                children= dmc.Paper(
                                    children=[
                                        dmc.Text("Maximum Value", c="dimmed", size= "sm"),
                                        dmc.Text(id= "metric-max", size="xl", fw=700),
                                    ], withBorder= True, p= "md", shadow= "xs",
                                ),
                            ),

                            dmc.GridCol(
                                span= 12,
                                children= dmc.Paper(
                                    children=[
                                        dmc.Text("Minimum Value", c="dimmed", size= "sm"),
                                        dmc.Text(id= "metric-min", size="xl", fw=700),
                                    ], withBorder= True, p= "md", shadow= "xs",
                                ),
                            ),
                        ]
                    )
                    
                ),

                # -- Colonne de droite (Graphic)
                dmc.GridCol(
                    span= 9,
                    children= dmc.Grid(
                        gutter = "md",
                        children = [
                            # Graphic bar de Channel
                            dmc.GridCol(
                                span = 8,
                                # "Graphic Bar Channel
                                children= dmc.Paper(
                                    children = [
                                        dcc.Graph(id='bar-channel'),
                                    ],
                                    withBorder= True, p= "md", style={**style_boite, "height": "300px"})
                            ),

                            # Graphic channel Pie
                            dmc.GridCol(
                                span = 4,
                                children= dmc.Paper(
                                    # "Graphic Pie Channel"
                                    children = [
                                        dcc.Graph(id='pie-channel'),
                                    ],
                                    withBorder= True, p= "md", style={**style_boite, "height": "300px"})
                            ),

                            # --- Graphic Boite a moustapha
                            dmc.GridCol(
                                span = 12,
                                children= dmc.Paper(
                                    #"Graphic Boite a Moustache",
                                    children = [
                                        dcc.Graph(id= "moustache-graph"),
                                        dcc.Graph(id='box-channel'),

                                    ],
                                    withBorder= True, p= "md", style={**style_boite, "height": "370px"})
                            ),
                        ]
                    )
                )
            ]
        ),

        html.Br(),

        # Selecteur du modele et graphique nuage a points
        dmc.Grid(
            gutter = "xs",
            children= [
                dmc.GridCol(
                    span= 12,
                    children= [
                        dmc.Select(
                            id = "dropdown-product",
                            label= "Select one model : ",
                            placeholder= "Choose your model",
                            data = [],
                            clearable= True,
                            searchable= True
                        )
                    ]
                ),

                dmc.GridCol(
                    span = 12,
                    children= dmc.Paper(
                        children= [
                            dcc.Graph(id='scatter-price')
                        ]
                    )
                ),

                ## FORECASTING MODELE
                dmc.Title("Forecast And Price Similator", order= 5, style={"marginBottom": 15}),
                dmc.GridCol(
                    span = 12,
                    children= dmc.Paper(
                        children= [
                            dcc.Graph(id = 'price_similator')  
                        ]
                    )
                ),

                ## FORECASTING PURCHASE
                dmc.Title("Forecast Purchase", order= 5, style={"marginBottom": 15}),
                dmc.GridCol(
                    span = 12,
                    children= dmc.Paper(
                        children= [
                            dcc.Graph(id = 'prediction')  
                        ]
                    )
                ), 
            ]

        ),

        html.Br(),

        # Graphic Monthly and Weekly Situation
        dmc.Title("Monthly and Weekly Situation", order= 5, style={"marginBottom": 15}),

        dmc.Grid(
            gutter = "md",
            children = [
                
                # --- Monthly Situation
                dmc.GridCol(
                    span = 12,
                    children = dmc.Paper(
                        children = [
                            dcc.Graph(id= "line-monthly"),
                        ], 
                        withBorder= True, p= "md", style={**style_boite, "height": "300px"})
                ),

                # --- Weekly Situation
                dmc.GridCol(
                    span = 12,
                    children = dmc.Paper(
                        children = [
                            dcc.Graph(id= "line-weekly"),
                        ],
                        withBorder= True, p= "md", style={**style_boite, "height": "300px"})
                )
            ]
        ),

        html.Br(),

        # Graphic Series
        dmc.Title("Choose your series", order= 5, style={"marginBottom": 15}),

        ## --- Selecteur multipleselect pour series
        dmc.MultiSelect(
            id = "multiselect-series",
            label = "Select multiple series : ",
            placeholder = "Choose your series",
            data = [],
            clearable = True,
            searchable = True
        ),
        html.Br(),

        ## --- Graphic Bar de series, Pie de series et Bar de channel par serie
        dmc.Grid(
            gutter= "xs", # Remplace className = "g-1"
            styles= {
                "backgroundColor" : "#F8F9FA",
                "borderRadius" : "8px",
                "padding" : "10px",
                "boxShadow": "0px 1px 3px rgba(0, 0, 0, 0.05)" # Optionnel pour embellir
            },

            children= [
                dmc.GridCol(
                    span= 4,
                    children = dmc.Paper(
                        children= [
                            #"Graphic Bar pour series",
                            dcc.Graph(id = "bar_series"),
                        ],
                        withBorder= True, p= "md", style={**style_boite, "height": "300px"})
                ),

                dmc.GridCol(
                    span= 4,
                    children = dmc.Paper(
                        children = [
                            #"Graphic Pie pour Series",
                            dcc.Graph(id = "pie_series"),
                        ],
                        withBorder= True, p= "md", style={**style_boite, "height": "300px"})
                ),

                dmc.GridCol(
                    span= 4,
                    children = dmc.Paper(
                        children = [
                            #"Graphic Bar qui affiche le channel par series"
                            dcc.Graph(id = "channel_series"),
                        ],
                        withBorder= True, p= "md", style={**style_boite, "height": "300px"})
                )
            ]
        ),

        html.Br(),

        # Graphic Models
        dmc.Title("Choose your models", order= 5, style={"marginBottom": 15}),

        ## --- Selecteur multipleselect pour models
        dmc.MultiSelect(
            id = "multiselect-models",
            label = "Select multiple models : ",
            placeholder = "Choose your models",
            data = [],
            clearable = True,
            searchable = True
        ),

        html.Br(),
        dmc.Grid(
            gutter = "md",
            children = [
                # -- Graphic Line models par mois
                dmc.GridCol(
                    span = 7,
                    children = dmc.Paper(
                        children = [
                            #"Graphic Line models par mois",
                            dcc.Graph(id = "model_months"),
                        ],
                        withBorder= True, p="md", style={**style_boite, "height": "300px"})
                ),

                # -- Graphic Bar models par Channel
                dmc.GridCol(
                    span = 5,
                    children = dmc.Paper(
                        children = [
                            #"Graphic Bar models par Channel",
                            dcc.Graph(id = "models_channel"), 
                        ],
                        withBorder= True, p="md", style={**style_boite, "height": "300px"})
                ),

                # -- Graphic Line models par week
                dmc.GridCol(
                    span = 12,
                    children = dmc.Paper(
                        children = [
                            #"Graphic Line models par week",
                            dcc.Graph(id = "models_weeks"), 
                        ],
                        withBorder= True, p="md", style={**style_boite, "height": "300px"})
                ),
            ]
        ),

        html.Br(),


        ## All Models graphic Bar et Pie
        dmc.Grid(
            gutter = "md",
            children= [
                # -- Colonne gauche graphic Bar all models
                dmc.GridCol(
                    span = 8, 
                    children= dmc.Paper(
                        children = [
                            #"Graphic Bar All models",
                            dcc.Graph(id = "all_models_bar"),
                        ],
                        withBorder= True, p= "md", style={**style_boite, "height": "300px"})
                ),

                # -- Colonne droite graphic Pie all models
                dmc.GridCol(
                    span = 4, 
                    children= dmc.Paper(
                        children = [
                            #"Graphic Pie all models",
                            dcc.Graph(id = "all_models_pie"),
                        ],
                        withBorder= True, p= "md", style={**style_boite, "height": "300px"})
                ),
            ]
        )
    
    ])

# ==========================================
# LE CALLBACK LISTE DEROULANTE 1
# ==========================================
@dash.callback(
        [Output('dropdown-product', 'data'),
         Output('dropdown-product', 'value'),
        ],
        [Input('date-picker-st-sp', 'start_date'),
         Input('date-picker-st-sp', 'end_date'),
        ]
)

def maj_liste_deroulanteOne(debut, fin):
    if not debut or not fin :
        produits_uniques = st_data_sp["Products"].unique()

    else :
        # Filtrer temporairement par date pour trouver les produits vendus sur cette periode
        start_date       = pd.to_datetime(debut)
        end_date         = pd.to_datetime(fin)
        df_temp          = st_data_sp[(st_data_sp["Date"] >= start_date) & (st_data_sp["Date"] <= end_date)]
        produits_uniques = df_temp["Products"].unique()


    # Formater les options pour le dmc.Select de Mantine
    options = [{"value": prod, "label": prod} for prod in produits_uniques]

    # Valeur par defaut : on prend le premier produit de la liste s'il y en a un
    valeur_par_defaut = produits_uniques[0] if len(produits_uniques) > 0 else None

    return options, valeur_par_defaut


# ==========================================
# LE CALLBACK LISTE DEROULANTE 2
# ==========================================
@dash.callback(
        [Output('multiselect-series', 'data'),
         Output('multiselect-series', 'value'),
        ],
        [Input('date-picker-st-sp', 'start_date'),
         Input('date-picker-st-sp', 'end_date'),
        ]
)

def maj_liste_deroulanteTwo(debut, fin):
    if not debut or not fin :
        series_uniques = st_data_sp["SERIES"].unique()

    else :
        # Filtrer temporairement par date pour trouver les produits vendus sur cette periode
        start_date     = pd.to_datetime(debut)
        end_date       = pd.to_datetime(fin)
        df_temp        = st_data_sp[(st_data_sp["Date"] >= start_date) & (st_data_sp["Date"] <= end_date)]
        series_uniques = df_temp["SERIES"].unique()


    # Formater les options pour le dmc.Select de Mantine
    options_series = [{"value": serie, "label": serie} for serie in series_uniques]

    # Valeur par defaut : on prend le premier produit de la liste s'il y en a un
    series_par_defaut = [series_uniques[0]] if len(series_uniques) > 0 else[]

    return options_series, series_par_defaut


# ==========================================
# LE CALLBACK LISTE DEROULANTE 3
# ==========================================
@dash.callback(
        [Output('multiselect-models', 'data'),
         Output('multiselect-models', 'value'),
        ],
        [Input('date-picker-st-sp', 'start_date'),
         Input('date-picker-st-sp', 'end_date'),
        ]
)

def maj_liste_deroulanteThree(debut, fin):
    if not debut or not fin :
        models_uniques = st_data_sp["Products"].unique()

    else :
        # Filtrer temporairement par date pour trouver les produits vendus sur cette periode
        start_date = pd.to_datetime(debut)
        end_date   = pd.to_datetime(fin) 
        df_temp          = st_data_sp[(st_data_sp["Date"] >= start_date) & (st_data_sp["Date"] <= end_date)]
        models_uniques = df_temp["Products"].unique()

    # Formater les options pour le dmc.Select de Mantine
    options_models = [{"value": models, "label": models} for models in models_uniques]

    # Valeur par defaut : on prend le premier produit de la liste s'il y en a un
    models_par_defaut = [models_uniques[0]] if len(models_uniques) > 0 else []

    return options_models, models_par_defaut


# ==========================================
# LE CALLBACK DE DISTRIBUTION
# ==========================================
@dash.callback(
    [
        # Metric
        Output('metric-achat', 'children'),
        Output('metric-revenu', 'children'),
        Output('metric-bestWeek', 'children'),
        Output('metric-badWeek', 'children'),
        Output('metric-average', 'children'),
        Output('metric-median', 'children'),
        Output('metric-ecarTyp', 'children'),
        Output('metric-max', 'children'),
        Output('metric-min', 'children'),

        # Graphic
        Output('bar-channel', 'figure'),
        Output('pie-channel', 'figure'),
        Output('moustache-graph', 'figure'),
        Output('box-channel', 'figure'),
        Output('scatter-price', 'figure'),
        Output('line-monthly', 'figure'),
        Output('line-weekly', 'figure'),
        Output('bar_series', 'figure'),
        Output('pie_series', 'figure'),
        Output('channel_series', 'figure'),
        Output('model_months', 'figure'),
        Output('models_channel', 'figure'),
        Output('models_weeks', 'figure'),
        Output('all_models_bar', 'figure'),
        Output('all_models_pie', 'figure'),

        # Graphic prediction
        Output('price_similator', 'figure'),
        Output('prediction', 'figure'),

        # Tableua
        Output('mon-tableau', 'data')
    ],
    [
        Input('date-picker-st-sp', 'start_date'),  # Input 1 : Date de début
        Input('date-picker-st-sp', 'end_date'),     # Input 2 : Date de fin
        Input('dropdown-product', 'value'),
        Input('multiselect-series', 'value'),
        Input('multiselect-models', 'value'),
    ]    
)
def filtrer_et_analyser_donnees(debut, fin, produit, series, models):   
    # 1. Sécurité : si une des deux dates est effacée par l'utilisateur
    if not debut or not fin:
        df_filtre = st_data_sp.copy()
    else:
        # 2. Filtrage strict du DataFrame Pandas avec vos variables 'debut' et 'fin'
        start_date = pd.to_datetime(debut)
        end_date = pd.to_datetime(fin)
        df_filtre = st_data_sp[(st_data_sp['Date'] >= start_date) & (st_data_sp['Date'] <= end_date)]

    if produit :
        df_all_model = df_filtre[df_filtre["Products"] == produit].sort_values('Weeks')
    else :
        df_all_model = df_filtre.copy()


    if series :
        df_all_series = df_filtre[df_filtre["SERIES"].isin(series)]
    else :
        df_all_series = df_filtre.copy()

    if models :
        df_all_models = df_filtre[df_filtre["Products"].isin(models)]
    else :
        df_all_models = df_filtre.copy()
        

    # --- 3. Utilisation du résultat filtré (df_filtre) dans le reste du programme ---
    #############################
    # A. Calcul des Métriques
    ###############################
    total_achat = df_filtre["Purchased_Qty"].sum()
    df_filtre["Investisment"] = df_filtre["Purchased_Qty"] * df_filtre["Prices_usd"]
    total_invest = df_filtre['Investisment'].sum()

    best_st_sp  = df_filtre.groupby("Weeks", as_index= False)["Purchased_Qty"].sum()
    best_week    = best_st_sp["Purchased_Qty"].max()
    bad_week     = best_st_sp["Purchased_Qty"].min()
    
    txt_achat    = f"{total_achat:,.2f} Pcs"
    txt_invest   = f"{total_invest} $"
    txt_bestWeek = f"{best_week :,.2f} Pcs"
    txt_badWeek  = f"{bad_week:,.2f} Pcs"

    ## Statistiques #####
    statis_group = df_filtre.groupby("Months", as_index= False)["Purchased_Qty"].sum()
    
    static_mean        = statis_group["Purchased_Qty"].mean()
    static_median      = statis_group["Purchased_Qty"].median()
    static_ecartType   = statis_group["Purchased_Qty"].std()
    maximum            = statis_group["Purchased_Qty"].max()
    minimum            = statis_group["Purchased_Qty"].min()

    ###################################
    # B. Graphique Bar pour Channel
    ##################################
    
    # B.1. Graphique en Bar pour channel Kin et Lushi
    channel = df_filtre.groupby("City", as_index= False)["Purchased_Qty"].sum()

    fig_bar_channel = px.bar(
        channel, 
        x="City", 
        y="Purchased_Qty", 
        color="City",
        text="Purchased_Qty",
        title="Channel-City situation for ST-SP"
    )
    fig_bar_channel.update_traces(textposition = 'outside')
    fig_bar_channel.update_layout(margin=dict(l=20, r=20, t=40, b=20), paper_bgcolor = '#F8F9FA', width = 580, height = 290)

    # B.2. Graphique en Pie pour channel Kin et Lushi
    fig_pie_chan = go.Figure(data = [go.Pie(labels = channel["City"], values= channel["Purchased_Qty"], title = "Channel-City Proportions for ST-SP", opacity=0.5)])
    fig_pie_chan.update_traces (hoverinfo='percent', textfont_size=15,textinfo= 'percent', pull= [0.05, 0, 0, 0, 0],textposition= 'inside', marker_line=dict(color='#FFFFFF', width=2))
    fig_pie_chan.update_layout(margin = dict(l=10, r=10, t=30, b=10), paper_bgcolor = '#F8F9FA', title_font= dict(size= 16), font= dict(size= 8), width = 280, height = 280)

    # B.3. Graphique en boite a moustache
    prime = df_filtre.groupby(["City", "Date"], as_index= False)["Purchased_Qty"].sum()
    fig_box_chan = px.box(prime, x="City", y="Purchased_Qty", color="City", title="ST-SP Sales breakdown by City", points= "outliers")
    fig_box_chan.update_layout(showlegend= False, height= 360, width= 400, margin=dict(l=20, r=20, t=50, b=20), paper_bgcolor = '#F8F9FA')

    # B.4. Graphique en Histogram pour channel
    prime_city = df_filtre.groupby("Date", as_index= False)["Purchased_Qty"].sum()
    fig_hist = px.histogram(prime_city, x= "Purchased_Qty", nbins= 30, title="ST-SP Breakdown of Purchased Qty", labels= {"Purchased_Qty":"Purchasesd Quantity"}, barmode= "overlay")
    fig_hist.update_layout(height= 360, width= 470, xaxis_title= "Purchased Qty", yaxis_title = "Frequency", margin = dict(l=10, r=10, t=30, b=10), paper_bgcolor = '#F8F9FA')



    # B.5. Graphique en bar au point pour comparer les prix par rappor a la vente

    models_scatter = df_all_model.groupby(["Products", "Weeks", "Prices_usd"], as_index= False)["Purchased_Qty"].sum()

    fig_scatter = make_subplots(specs=[[{"secondary_y": True}]])

    # Axe Y1 (Gauche) : Volume d'achats (Histogramme)

    fig_scatter.add_trace(
        go.Bar(
            x= models_scatter["Weeks"],
            y= models_scatter["Purchased_Qty"],
            name="Purchases",
            marker_color= 'royalblue',
            opacity=0.6, 

            text = models_scatter["Purchased_Qty"],
            texttemplate= "%{text:,0f}",
            textposition = "outside",
            textfont= dict(size=10)
        ),
        secondary_y= False
    )

    # Axe Y2 (Droite) : Evolution du prix (Ligne)
    fig_scatter.add_trace(
        go.Scatter(
            x= models_scatter["Weeks"],
            y= models_scatter["Prices_usd"],
            name="Prices",
            mode='lines+markers',
            # ICI
            text = models_scatter["Prices_usd"],
            texttemplate="%{text:.2f}",
            textposition="top center",
            textfont = dict(size=10),
            ####
            line=dict(color='firebrick', width=3)
        ),
        secondary_y=True
    )

    # Mise en forme du graphique
    fig_scatter.update_layout(
        title= f"Impact of Price on Purchases - {produit}",
        xaxis_title = "Weeks",
        hovermode= "x unified",
        template= "plotly_white"
    )

    fig_scatter.update_yaxes(title_text="Purchasing Volume", secondary_y=False)
    fig_scatter.update_yaxes(title_text="Prices ($)", secondary_y=True)
    fig_scatter.update_layout(height= 300, width= 1180, margin = dict(l=10, r=10, t=30, b=10), paper_bgcolor = '#F8F9FA', uniformtext_minsize=8, uniformtext_mode="hide")



    # B.6. Graphique en Line sur la situation mensuelle
    monthly = df_filtre.groupby("Months", as_index= False)["Purchased_Qty"].sum()
    monthly_fig = px.line(monthly , x="Months", y="Purchased_Qty", text= "Purchased_Qty", title="ST-SP Monthly Sell FOR ST-SP")
    monthly_fig.update_traces(textposition = 'top center')
    monthly_fig.update_layout(margin = dict(l=10, r=10, t=30, b=10), paper_bgcolor = '#F8F9FA', width = 1180, height = 300)

    # B.7. Graphique en Line sur la situation semestriel
    weekly = df_filtre.groupby("Date", as_index= False)["Purchased_Qty"].sum()
    weekly_fig = px.line(weekly , x="Date", y="Purchased_Qty", text= "Purchased_Qty", title="ST-SP Weekly Sell FOR ST-SP")
    weekly_fig.update_traces(textposition = 'top center')
    weekly_fig.update_layout(margin = dict(l=10, r=10, t=30, b=10), paper_bgcolor = '#F8F9FA', width = 1180, height = 300)

    # B.8. Graphique en Bar sur la series
    series_sp = df_all_series.groupby("SERIES", as_index= False)["Purchased_Qty"].sum()
    fig_bar_series = px.bar(series_sp, x="SERIES", y="Purchased_Qty", color="SERIES", text="Purchased_Qty", title="Channel-Series situation for ST-SP",)
    fig_bar_series.update_traces(textposition = 'outside')
    fig_bar_series.update_layout(margin=dict(l=20, r=20, t=40, b=20), paper_bgcolor = '#F8F9FA', width = 380, height = 290)

    # B.9. Graphique en Pie sur la series
    fig_pie_series = go.Figure(data = [go.Pie(labels = series_sp["SERIES"], values= series_sp["Purchased_Qty"], title = "Channel-series Proportions for ST-SP", opacity=0.5)])
    fig_pie_series.update_traces (hoverinfo='percent', textfont_size=15,textinfo= 'percent', pull= [0.05, 0, 0, 0, 0],textposition= 'inside', marker_line=dict(color='#FFFFFF', width=2))
    fig_pie_series.update_layout(margin = dict(l=10, r=10, t=30, b=10), paper_bgcolor = '#F8F9FA', title_font= dict(size= 16), font= dict(size= 8), width = 380, height = 280)

    # B.10. Graphique en Bar sur la series par channel
    series_sp_chan = df_all_series.groupby(["SERIES", "City"], as_index= False)["Purchased_Qty"].sum()
    fig_bar_series_chan = px.bar(series_sp_chan, x="City", y="Purchased_Qty", color="SERIES", text="Purchased_Qty", title="Channel-Series situation for ST-SP",)
    fig_bar_series_chan.update_traces(textposition = 'outside')
    fig_bar_series_chan.update_layout(showlegend= False, margin=dict(l=20, r=20, t=40, b=20), paper_bgcolor = '#F8F9FA', width = 380, height = 290)

    # B.11. Graphique en Line par models par mois
    model_line = df_all_models.groupby(["Products", "Months"], as_index= False)["Purchased_Qty"].sum()
    model_line_fig = px.line(model_line , x="Months", y="Purchased_Qty", color = "Products", text= "Purchased_Qty", title="ST-SP Monthly Purchases by models")
    model_line_fig.update_traces(textposition = 'top center')
    model_line_fig.update_layout(margin = dict(l=20, r=10, t=30, b=10), paper_bgcolor = '#F8F9FA', width = 670, height = 300)


    # B.12. Graphique en Bar sur la series par channel
    models_sp_chan = df_all_models.groupby(["Products", "City"], as_index= False)["Purchased_Qty"].sum()
    fig_bar_modelx_chan = px.bar(models_sp_chan, x="City", y="Purchased_Qty", color="Products", text="Purchased_Qty", title="Channel-Models situation for ST-SP",)
    fig_bar_modelx_chan.update_traces(textposition = 'outside')
    fig_bar_modelx_chan.update_layout(showlegend= False, margin=dict(l=20, r=20, t=40, b=20), paper_bgcolor = '#F8F9FA', width = 480, height = 290)

    # B.13. Graphique en Line par models par weeks
    model_weeks = df_all_models.groupby(["Products", "Date"], as_index= False)["Purchased_Qty"].sum()
    model_weeks_fig = px.line(model_weeks , x="Date", y="Purchased_Qty", color = "Products", text= "Purchased_Qty", title="ST-SP Weekly Purchases by models")
    model_weeks_fig.update_traces(textposition = 'top center')
    model_weeks_fig.update_layout(margin = dict(l=10, r=10, t=30, b=10), paper_bgcolor = '#F8F9FA', width = 1180, height = 300)
  
    # B.14. Graphique en Bar sur all models
    all_model_chan = df_filtre.groupby("Products", as_index= False)["Purchased_Qty"].sum()
    all_model_bar = px.bar(all_model_chan, x="Products", y="Purchased_Qty", color="Products", text="Purchased_Qty", title="All models situation for ST-SP",)
    all_model_bar.update_traces(textposition = 'outside')
    all_model_bar.update_layout(margin=dict(l=20, r=20, t=40, b=20), paper_bgcolor = '#F8F9FA', showlegend= False, width = 790, height = 290)

    # B.15. Graphique en Pie sur all models
    all_model_pie = go.Figure(data = [go.Pie(labels = all_model_chan["Products"], values= all_model_chan["Purchased_Qty"], title = "All models Proportions for ST-SP", opacity=0.5)])
    all_model_pie.update_traces (hoverinfo='percent', textfont_size=15,textinfo= 'percent', pull= [0.05, 0, 0, 0, 0],textposition= 'inside', marker_line=dict(color='#FFFFFF', width=2))
    all_model_pie.update_layout(margin = dict(l=10, r=10, t=30, b=10), paper_bgcolor = '#F8F9FA', title_font= dict(size= 16), font= dict(size= 8), width = 380, height = 280)


    ####################################################
    # C. Préparation des données pour VOTRE DataTable
    ####################################################
    # On transforme simplement le dataframe filtré en dictionnaire 'records'
    donnees_tableau = df_filtre.to_dict("records")


    ####################################################
    # D. Prédiction et  Price Simulator
    ####################################################

    #########################
    #########################
    ## Price Similateur

    # =====================================================
    # 0. CONFIG : à adapter
    # =====================================================
    DATE_COL = "Date"             # date fine de l'achat
    QTY_COL = "Purchased_Qty"     # quantité achetée
    PRICE_COL = "Prices_usd"      # prix unitaire d'achat <- à adapter
    FREQ = "W"                    # "W" = semaine
    HORIZON = 8                   # nb de semaines à prévoir
    SCENARIOS = {                 # variation de prix testée (en %)
        "Prix -10%": -0.10,
        "Prix actuel": 0.0,
        "Prix +10%": +0.10,
    }

    # =====================================================
    # 1. DONNÉES : quantité + prix moyen pondéré par semaine
    # =====================================================

    def prepare_series_with_price(df, date_col, qty_col, price_col, freq="W"):
        s = df.copy()
        s[date_col] = pd.to_datetime(s[date_col])
        s["amount"] = s[qty_col] * s[price_col]

        g = s.set_index(date_col).resample(freq).agg({qty_col: "sum", "amount": "sum"})

        # Prix moyen pondéré par les quantités ; semaine sans achat -> on reprend le dernier prix connu
        g["price"] = g["amount"] / g[qty_col].replace(0, np.nan)
        g["price"] = g["price"].ffill().bfill()

        out = g.reset_index().rename(columns={date_col: "ds", qty_col: "y"})[["ds", "y", "price"]]

        # Retire la dernière période si elle n'est pas terminée
        today = pd.Timestamp.today().normalize()
        if out["ds"].iloc[-1] > today:
            out = out.iloc[:-1]

        out["y"] = out["y"].clip(lower=0)
        return out

    data_prix = prepare_series_with_price(df_all_model, DATE_COL, QTY_COL, PRICE_COL, FREQ)


    # Le prix a-t-il assez varié pour qu'on puisse mesurer un effet ?
    cv_price = data_prix["price"].std() / data_prix["price"].mean()
    #print(f"Prix min/max : {data_prix['price'].min():.2f} / {data_prix['price'].max():.2f} "
        #f"(variation relative : {cv_price:.1%})")
    if cv_price < 0.03:
        print("ATTENTION : le prix varie très peu, l'effet estimé sera peu fiable.")
    print(f"Corrélation prix / quantité : {data_prix['y'].corr(data_prix['price']):.2f}")


    # =====================================================
    # 2. MODÈLE AVEC LE PRIX COMME RÉGRESSEUR
    # =====================================================
    model_prix = Prophet(
        yearly_seasonality=False,
        weekly_seasonality=False,
        daily_seasonality=False,
        changepoint_prior_scale=0.01,
        interval_width=0.8,
    )
    model_prix.add_regressor("price", standardize=True)
    model_prix.fit(data_prix)

    # Effet estimé du prix : coef = variation de quantité hebdo pour +1 unité de prix
    coefs = regressor_coefficients(model_prix)
    #print("\nEffet estimé du prix :")
    #print(coefs[["regressor", "coef_lower", "coef", "coef_upper"]].round(2).to_string(index=False))
    #print("(si coef_lower et coef_upper ont le même signe, l'effet est plus net ; "
        #"sinon l'effet est incertain)")

    # Contrôle indépendant : élasticité simple (régression log-log)
    mask = (data_prix["y"] > 0) & (data_prix["price"] > 0)
    elasticity = np.polyfit(np.log(data_prix.loc[mask, "price"]), np.log(data_prix.loc[mask, "y"]), 1)[0]
    #print(f"\nÉlasticité log-log approximative : {elasticity:.2f} "
        #"(ex. -1.5 => +10% de prix ~ -15% de quantité)")


    # =====================================================
    # 3. SIMULATION DE SCÉNARIOS DE PRIX
    # =====================================================
    last_price = data_prix["price"].iloc[-1]   # ou data["price"].tail(4).mean() pour lisser
    future_dates = model_prix.make_future_dataframe(periods=HORIZON, freq=FREQ)
    n_hist = len(data_prix)

    results = {}
    for name, pct in SCENARIOS.items():
        fut = future_dates.copy()
        # historique : prix réels ; futur : prix du scénario
        fut["price"] = list(data_prix["price"]) + [last_price * (1 + pct)] * (len(fut) - n_hist)
        fc = model_prix.predict(fut)
        for col in ["yhat", "yhat_lower", "yhat_upper"]:
            fc[col] = fc[col].clip(lower=0)
        results[name] = fc[fc["ds"] > data_prix["ds"].max()]

    # Tableau de synthèse
    base_total = results["Prix actuel"]["yhat"].sum()
    rows = []
    for name, pct in SCENARIOS.items():
        total = results[name]["yhat"].sum()
        rows.append({
            "Scénario": name,
            "Prix simulé": round(last_price * (1 + pct), 2),
            f"Total prévu ({HORIZON} sem.)": round(total),
            "Écart vs prix actuel": f"{(total / base_total - 1):+.1%}",
        })
    summary = pd.DataFrame(rows)
    #print("\n", summary.to_string(index=False))

    # =====================================================
    # 4. GRAPHIQUE
    # =====================================================
    fig_prix = go.Figure()
    fig_prix.add_trace(go.Scatter(x=data_prix["ds"], y=data_prix["y"], mode="lines+markers",
                            name="Actual Purchases", line=dict(color="rgb(0, 204, 150)")))
    colors = {"Prix -10%": "rgb(44, 160, 44)", "Prix actuel": "rgb(120, 120, 120)", "Prix +10%": "rgb(214, 39, 40)"}
    for name, fc in results.items():
        fig_prix.add_trace(go.Scatter(x=fc["ds"], y=fc["yhat"], mode="lines+markers",
                                name=name, line=dict(color=colors.get(name))))
    fig_prix.update_layout(
        title="Price Simulator : impact du prix sur les achats",
        xaxis_title="Weeks", yaxis_title="Purchased Quantity",
        yaxis=dict(rangemode="tozero"),
        template="plotly_white", height=350, width=1180,
    )
    
    #fig_prix.show()

    fig_prix.update_layout(
        title= "Purchase Forecast by model and Price Similator", 
        xaxis_title = "Weeks",
        yaxis_title = "Purchased Quantity",
        yaxis=dict(rangemode="tozero"),   # l'axe ne descend plus sous 0
        template = "plotly_white",
        height= 300,
        width= 1180
    ) 

    #######################################
    #######################################
    # Prediction
    #################
    
    # Regrouper les achats par mois
    prediction = st_data_sp.groupby("Months")["Purchased_Qty"].sum().reset_index()
    prediction = prediction.rename(columns={"Months":"ds", "Purchased_Qty":"y"})  # On renome la colonne "Months" en "ds" et celui de "Purchased_Qty" en "y". Car Prophet ne reconnait que ces noms
    
    # Creation du modèle Prophet (Modele)
    purchases = Prophet(
        yearly_seasonality = False, 
        weekly_seasonality = False,
        daily_seasonality  = False,
        changepoint_prior_scale= 0.01, # Tendance rigide (defaut 0.05)
        interval_width= 0.8
    )
    
    # Entrainement du model
    purchases.fit(prediction) # On entraine le modele sur nos donnees historiques
    
    # Creation des dates futures
    future = purchases.make_future_dataframe(periods = 3, freq= "MS")
    
    # Prevision
    forecast = purchases.predict(future)
    
    # Pas de valeurs négatives
    for col in ["yhat", "yhat_lower", "yhat_upper"]:
            forecast[col] = forecast[col].clip(lower=0)
    
    # Garder uniquement les previsions futures
    future_forecast = forecast[forecast["ds"] > prediction["ds"].max()]
    
    ############
    ## Graphique
    ##################
    
    # 1. Figure par model
    fig_predict = go.Figure()
    
    # Intervalle de confiance AVANT les lignes (il passe derrière) avec couleur explicite
    fig_predict.add_trace(go.Scatter(
        x=future_forecast["ds"], 
        y=future_forecast["yhat_upper"],
        mode="lines", 
        line=dict(width=0), 
        showlegend=False, 
        hoverinfo="skip",
        )
    )
    
    fig_predict.add_trace(go.Scatter(
        x=future_forecast["ds"], 
        y=future_forecast["yhat_lower"],
        mode="lines", 
        line=dict(width=0), fill="tonexty",
        fillcolor="rgba(214, 69, 65, 0.2)",   # <- sans fillcolor, l'intervalle peut rester invisible
        name="Confidence Interval", 
        hoverinfo="skip",
        )
    )
    
    # Achats historiques (Achats réels)
    fig_predict.add_trace(go.Scatter(
        x= prediction["ds"], 
        y= prediction["y"], 
        mode = "lines+markers", 
        name= "Actual Purchases"
        )
    )
    
    # Prévision
    fig_predict.add_trace(
        go.Scatter(
            x= future_forecast["ds"],
            y = future_forecast["yhat"],
            mode = "lines+markers",
            name= "Forecast Purchases", 
            line=dict(color="rgb(214, 69, 65)")
        )
    )
    
    
    fig_predict.update_layout(
        title= "Purchase Forecast", 
        xaxis_title = "Months",
        yaxis_title = "Purchased Quantity",
        yaxis=dict(rangemode="tozero"),   # l'axe ne descend plus sous 0
        template = "plotly_white",
        height= 300,
        width= 1180
    ) 

    ##########################################################
    # 4. Envoi simultané aux composants graphiques et métriques
    ################
    return txt_achat, txt_invest, txt_bestWeek, txt_badWeek, static_mean, static_median, static_ecartType, maximum, minimum, fig_bar_channel, fig_pie_chan, fig_box_chan, fig_hist, fig_scatter, monthly_fig, weekly_fig, fig_bar_series, fig_pie_series, fig_bar_series_chan, model_line_fig, fig_bar_modelx_chan, model_weeks_fig, all_model_bar, all_model_pie, fig_prix, fig_predict, donnees_tableau



