import streamlit as st
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import joblib
import numpy as np
import os
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score


from configurazione_utils import load_settings

impostazioni = load_settings()
titolo = impostazioni.get("titolo_dashboard", "Segmentazione Clientela")
modalita = impostazioni.get("modalita", "demo")

st.set_page_config(page_title=titolo, layout="wide")
st.title(titolo)



st.sidebar.header("Dati")
file_caricato = st.sidebar.file_uploader(
    "Caricare file clienti (CSV)",
    type="csv",
    help="Deve avere le colonne: numero_richieste, spesa_totale, giorni_ultimo_utilizzo, zona, categoria",
)


modalita_attuale ="produzione" if file_caricato is not None else modalita
badge = "Modalità Demo" if modalita_attuale == "demo" else "Modalità Produzione"
st.caption(badge)

@st.cache_data
def load_current_data():
    return pd.read_csv("data/cluster_clienti.csv")


@st.cache_resource
def load_model():
    scaler = joblib.load("risultati/scaler.pkl")
    kmeans = joblib.load("risultati/modello_kmeans.pkl")
    features = joblib.load("risultati/features.pkl")
    return scaler, kmeans, features


@st.cache_data(show_spinner="Calcolo la qualità del clustering sul dataset attuale...")
def calcolo_qualita(features_dati, k_range=tuple(range(2, 8)), seed=42):
    scaler_att = StandardScaler()
    X_att = scaler_att.fit_transform(features_dati)
    inertie = []
    silhouette = {}
    for k in k_range:
        km = KMeans(n_clusters=k, random_state=seed, n_init=10)
        etichette = km.fit_predict(X_att)
        inertie.append(km.inertia_)
        silhouette[k] = silhouette_score(X_att, etichette)
    return inertie, silhouette


if not os.path.exists("data/cluster_clienti.csv"):
    st.warning(
        "Nessun dato disponibile. Esegui, da terminale, in ordine:\n\n"
        "1. `python code\\generazione_dati.py`\n"
        "2. `python code\\clustering.py`\n\n"
        "poi ricarica la pagina."
    )
    st.stop()


if file_caricato is not None:
    df_grezzo = pd.read_csv(file_caricato)
    st.sidebar.success(f"File caricato: {len(df_grezzo)} clienti")
else:
    df_grezzo = load_current_data()

scaler, kmeans, features = load_model()
df = df_grezzo


if "cluster" not in df.columns:
    colonne_mancanti = [c for c in features if c not in df.columns]
    if colonne_mancanti:
        st.error(f"Il file caricato non ha le colonne necessarie: {colonne_mancanti}")
        st.stop()

    valori_mancanti = {c: int (df[c].isna().sum()) for c in features if df[c].isna().any()}
    if valori_mancanti:
        for c in valori_mancanti:
            df[c]= df[c].fillna(df[c].median())
        st.sidebar.warning(
            "Valori mancanti riempiti con la mediana della colonna: "
            + ", ".join(f"{c} ({n})" for c, n in valori_mancanti.items())
        )

    X_scaled = scaler.transform(df[features])
    df["cluster"] = kmeans.predict(X_scaled)
    st.sidebar.info("Cluster calcolati automaticamente dal file caricato")

ETICHETTE = {
        2: ["Clienti attivi", "Clienti inattivi"],
        3: ["Clienti attivi", "Clienti occasionali", "Clienti inattivi"],
        4: ["Clienti assidui", "Clienti attivi", "Clienti occasionali", "Clienti inattivi"],
        5: ["Clienti assidui", "Clienti attivi", "Clienti occasionali","Clienti sporadici", "Clienti inattivi"],
    }
def etichetta_cluster(df, colonna_ordinamento="numero_richieste"):
        medie = df.groupby("cluster")[colonna_ordinamento].mean()
        k = len(medie)
        nomi = ETICHETTE.get(k, [f"Gruppo {i+1}" for i in range(k)])
        ordinati = medie.sort_values(ascending=False).index.tolist()
        return {c: nomi[i] for i, c in enumerate(ordinati)}

etichette = etichetta_cluster(df)
    

    



st.subheader("Qualità del clustering con il dataset attuale")
st.caption(
    "Grafico del gomito e Silhouette ricalcolati da k=2 a k=7 solo sui dati attualmente caricati"
)

dati_qualita = df[features].copy()
for col in features:
    if dati_qualita[col].isna().any():
        dati_qualita[col] = dati_qualita[col].fillna(dati_qualita[col].median())

inertie, silhouette_k = calcolo_qualita(dati_qualita)
k_disponibili = list(silhouette_k.keys())

gomito_col, silhouette_col = st.columns(2)

with gomito_col:
    gomito_fig, gomito_asse = plt.subplots(figsize=(5, 3.5))
    gomito_asse.plot(k_disponibili, inertie, marker="o")
    gomito_asse.set_xlabel("Numero di cluster (k)")
    gomito_asse.set_ylabel("Inertia")
    gomito_asse.set_title("Metodo del gomito")
    st.pyplot(gomito_fig)


with silhouette_col:
    silhouette_fig, silhouette_asse = plt.subplots(figsize=(5, 3.5))
    silhouette_asse.bar([str(k) for k in k_disponibili], [silhouette_k[k] for k in k_disponibili])
    silhouette_asse.set_xlabel("Numero di cluster (k)")
    silhouette_asse.set_ylabel("Silhouette score")
    silhouette_asse.set_title("Confronto Silhouette al variare di k")
    st.pyplot(silhouette_fig)



st.sidebar.header("Filtri")
zone_sel = st.sidebar.multiselect("Zona", options=sorted(df["zona"].unique()), default=list(df["zona"].unique()))
cat_sel = st.sidebar.multiselect("Categoria", options=sorted(df["categoria"].unique()), default=list(df["categoria"].unique()))


periodo=None
if "data_iscrizione" in df.columns:
    date_iscrizione = pd.to_datetime(df["data_iscrizione"])
    periodo = st.sidebar.date_input(
        "Periodo di iscrizione",
        value=(date_iscrizione.min().date(), date_iscrizione.max().date()),
        min_value=date_iscrizione.min().date(),
        max_value=date_iscrizione.max().date(),
        help="Seleziona data inizio e fine",   
    )

giorni_max = st.sidebar.slider(
    "Giorni massimi dall'utilizzo",
    0, int(df["giorni_ultimo_utilizzo"].max()), int(df["giorni_ultimo_utilizzo"].max())
)


maschera = (
    df["zona"].isin(zone_sel)
    & df["categoria"].isin(cat_sel)
    & (df["giorni_ultimo_utilizzo"] <= giorni_max)
)


if periodo is not None and isinstance(periodo, (list, tuple)) and len(periodo) == 2:
    maschera &= date_iscrizione.dt.date.between(periodo[0], periodo[1])

df_filtrato = df[maschera]

st.caption(f"Clienti visualizzati: {len(df_filtrato)} / {len(df)}")

if len(features) < 2:
    st.info("Servono almeno 2 variabili per il grafico a dispersione")
else:
    st.subheader(f"Distribuzione clienti: {features[0]} x {features[1]}")
    fig, ax = plt.subplots(figsize=(8,5))
    cmap = plt.get_cmap("tab10")
    for cluster_id in sorted(df_filtrato["cluster"].unique()):
        sotto = df_filtrato[df_filtrato["cluster"] == cluster_id]
        ax.scatter(
            sotto[features[0]],
            sotto[features[1]],
            color = cmap(cluster_id % 10),
            alpha = 0.7,
            label = etichette.get (cluster_id, f"Cluster {cluster_id}")
        )
    ax.set_xlabel(features[0])
    ax.set_ylabel(features[1])
    ax.legend(title="Gruppo")
    st.pyplot(fig)


st.subheader("Numerosità per cluster")
conteggi = df_filtrato["cluster"].value_counts().sort_index()
cols = st.columns(len(conteggi))
for col, (cluster_id, count) in zip(cols, conteggi.items()):
    col.metric(etichette.get(cluster_id, f"Cluster {cluster_id}"), count)


st.subheader("Profilo dei cluster")
colonne_profilo = features + (["media_spesa"] if "media_spesa" in df_filtrato.columns else [])
profilo = df_filtrato.groupby("cluster")[colonne_profilo].mean().round(2)
profilo["numerosita"] = df_filtrato.groupby("cluster").size()
profilo.index = profilo.index.map(etichette)
profilo.index.name = "Gruppo"
st.dataframe(profilo, use_container_width=True)


st.subheader("Assegna un nuovo cliente a un cluster")
st.caption(f"Inserisci valori per: {','.join(features)}")
cols_input = st.columns(len(features))
valori_input = []
for col, nome_feature in zip(cols_input, features):
    with col:
        valore = st.number_input(nome_feature, min_value=0.0, value=0.0, step=1.0, key=f"nuovo_{nome_feature}")
        valori_input.append(valore)


if st.button("CALCOLA CLUSTER"):
    X_nuovo = np.array([valori_input])
    X_scaled = scaler.transform(X_nuovo)
    cluster_prediction = int(kmeans.predict(X_scaled)[0])
    st.success(f"Il nuovo cliente è stato assegnato al **Cluster {cluster_prediction}**")



    





