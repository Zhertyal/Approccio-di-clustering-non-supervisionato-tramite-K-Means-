"""
clustering.py
------------------
Clustering di KMeans, impostata come una funzione richiamabile sia dal terminale che dalla
pagina di Configurazione dashboard qualunque sia il dataset

"""

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import joblib
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

CARATTERISTICHE_DEFAULT = ["numero_richieste", "spesa_totale", "giorni_ultimo_utilizzo"]


def esegui_clustering(
        input_csv="data/clienti.csv",
        output_csv="data/cluster_clienti.csv",
        output_dir="risultati",
        features=None,
        k_range=range(2,8),
        k_candidati=(3,4,5),
        seed=42,
):
    """
    Esegue l'intero clustering e lo salva sul disco.
    
    Restituisce un dizionario con i risultati principali,
    utile per un riepilogo nella dashboard
    (k scelto, silhouette, profilo)
    """
    features= features or CARATTERISTICHE_DEFAULT
    os.makedirs(output_dir, exist_ok=True)


    #caricamento
    df = pd.read_csv(input_csv)


    #pulizia valori nulli
    for col in features:
        if df[col].isna().any():
            df[col] = df[col].fillna(df[col].median())



    #selezione variabili
    X = df[features].copy()


    #normalizzazione
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)


    #confronto k
    inertie=[]
    silhouette_scores={}
    for k in k_range:
        km = KMeans(n_clusters=k, random_state=seed, n_init=10)
        labels = km.fit_predict(X_scaled)
        inertie.append(km.inertia_)
        silhouette_scores[k] = silhouette_score(X_scaled, labels)


    #grafico gomito
    plt.figure(figsize=(6,4))
    plt.plot(list (k_range), inertie, marker="o")
    plt.xlabel("Numero cluster (k)")
    plt.ylabel("Inertia")
    plt.title("Metodo del gomito")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "grafico_gomito.png"), dpi=150)
    plt.close()


    #valore silhouette
    plt.figure(figsize=(6,4))
    plt.bar([str(k) for k in silhouette_scores.keys()], list(silhouette_scores.values()))
    plt.xlabel("Numero cluster (k)")
    plt.ylabel("Valore Silhouette")
    plt.title("Confronto Valore Silhouette al variare di k")
    plt.savefig(os.path.join(output_dir, "Valore_Silhouette.png"), dpi=150)
    plt.close()



    #scelta k migliore
    candidati_disponibili = [k for k in k_candidati if k in silhouette_scores]
    candidati = {k: silhouette_scores[k] for k in candidati_disponibili}
    migliore_k = max(candidati, key=candidati.get)

    if not candidati:
        raise ValueError(f"Nessun candidato {tuple(k_candidati)} è dentro k_range {list(k_range)}")


    
    
    #modello finale e assegnazione
    finale_kmeans = KMeans(n_clusters=migliore_k, random_state=seed, n_init=10)
    df["cluster"] = finale_kmeans.fit_predict(X_scaled)




    #esportazione
    df.to_csv(output_csv, index=False)

    profilo= df.groupby("cluster")[features].mean().round(1)
    profilo["numerosita"]= df.groupby("cluster").size()
    profilo.to_csv(os.path.join(output_dir, "cluster_profili.csv"))



    #salvataggio
    joblib.dump(scaler, os.path.join(output_dir, "scaler.pkl"))
    joblib.dump(finale_kmeans, os.path.join(output_dir, "modello_kmeans.pkl"))
    joblib.dump(features, os.path.join(output_dir, "features.pkl"))




    #restituzione valore (dizionario riepilogo)
    return {
        "k_scelto" : migliore_k,
        "silhouette_candidati" : candidati,
        "silhouette_k" : silhouette_scores,
        "profilo" : profilo,
        "n_clienti" : len(df),
        "features" : features,
    }



if __name__ == "__main__":
    risultati = esegui_clustering()
    print(f"Righe elaborate: {risultati['n_clienti']}")
    print(f"Confronto Silhouette: {risultati['silhouette_candidati']}")
    print(f"K_scelto: {risultati['k_scelto']}")
    print("\nProfilo dei cluster:")
    print(risultati["profilo"])


    










    


