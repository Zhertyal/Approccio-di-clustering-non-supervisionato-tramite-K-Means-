"""
generazione_dati.py
-------------------
Generazione di un dataset sintetico per un servizio di trasporto NCC
(cambiando la configurazione è fattibile per qualsiasi altro settore)

La suddivisione è fatta in 2 parti:

1.CONFIGURAZIONE_DEMO: configurazione fissa usata come esempio
2.CORPO: funzioni generiche che trasformano una qualunque configurazione in un dataset
"""

import numpy as np
import pandas as pd
from datetime import timedelta, date

#CONFIGURAZIONE_DEMO : parametri originali
CONFIGURAZIONE_DEMO = {
    "seed":14,
    "giorni_osservazione": 120,
    "percorso_output": "data/clienti.csv",

    "gruppi": [
        {"nome": "assiduo",          "n":165, "richieste_range": (30,60), "giorni_range":(1,15)},
        {"nome": "occasionale",      "n":160, "richieste_range": (6,15), "giorni_range":(16,30)},
        {"nome": "nuovo_cliente",    "n":60, "richieste_range": (2,4), "giorni_range":(31,90)},
        {"nome": "cliente_inattivo", "n":65, "richieste_range": (1,2), "giorni_range":(91,120)},
    ],

    "categorie": {
        "Business":             0.40,
        "Turistico":            0.30,
        "Navetta aeroportuale": 0.20,
        "Eventi e Cerimonie":   0.10,
    },

    "prezzi_base_zone": {
        "Centro":             22,
        "Periferia Nord":     26,
        "Periferia Sud":      34,
        "Zona Aereoportuale": 45,
        "Fuori Provincia":    57,
        "Isole":              70,
    },
    "probabilita_zone": [0.25, 0.20, 0.20, 0.15, 0.10, 0.10],

    "surplus_servizi": {
        "Standard":          0,
        "Urgente":           10,
        "Orario Concordato": 5,
    },

    "range_rumore_prezzo": (0.85, 1.15),
    "n_valori_mancanti": 8,   
}



#CORPO: logica generica per il funzionamento del codice

def generazione_clienti(n, richieste_range, giorni_range, nome_gruppo):
    """Generazione n clienti con recency e richieste casuali nel range dati."""
    numero_richieste=np.random.randint(richieste_range[0], richieste_range[1], size=n)
    giorni_ultimo_utilizzo=np.random.randint(giorni_range[0], giorni_range[1], size=n)
    return pd.DataFrame({
        "numero_richieste": numero_richieste,
        "giorni_ultimo_utilizzo": giorni_ultimo_utilizzo,
        "gruppo": nome_gruppo
    })


def controllo_config(cfg):
    """Controllo di coerenza prima di generare i dati"""
    prob_tot_categorie = sum(cfg["categorie"].values()) #prende i valori del dizionario e li somma
    assert abs(prob_tot_categorie - 1.0) < 1e-6, \
        f"Le probabilità di 'categorie' devono sommare a 1.0 (attuale: {prob_tot_categorie:.3f})"

    prob_tot_zone = sum(cfg["probabilita_zone"]) #è già una lista quindi .values() non serve
    assert abs(prob_tot_zone - 1.0) < 1e-6, \
        f"Le probabilita di 'probabilita_zone' devono sommare a 1.0 (attuale: {prob_tot_zone:.3f})"

    assert len(cfg["probabilita_zone"]) == len(cfg["prezzi_base_zone"]), \
        "probabilita_zone deve avere la stessa lunghezza di prezzi_base_zone"

    assert len(cfg["gruppi"]) >= 1, "Deve esserci almeno un gruppo di comportamento"

    for g in cfg["gruppi"]: #il limite superiore non può superare la finestra di osservazione
        assert g["giorni_range"][1] <= cfg["giorni_osservazione"], \
            f"Il gruppo '{g['nome']} ha una recency oltre la finestra di osservazione"
        assert g["n"] > 0, f"Il gruppo '{g['nome']} deve avere almeno 1 cliente" 


def generazione_dataset(cfg):
    """Generazione del dataset completo sulla base della configurazione e salvato su disco"""
    np.random.seed(cfg["seed"])
    controllo_config(cfg)

    #genera i gruppi
    gruppi_df = [
        generazione_clienti(g["n"], g["richieste_range"], g["giorni_range"], g["nome"])
        for g in cfg["gruppi"]
    ]
    df= pd.concat(gruppi_df, ignore_index=True)
    df= df.sample(frac=1, random_state=cfg["seed"]).reset_index(drop=True)


    #ID cliente
    df.insert(0, "ID_Cliente", [f"CL{str(i+1).zfill(4)}" for i in range(len(df))])


    #Categoria
    nomi_categorie= list(cfg["categorie"].keys())
    prob_categorie= list(cfg["categorie"].values())
    df["categoria"]= np.random.choice(nomi_categorie, size=len(df), p=prob_categorie)


    #Zona
    nomi_zone= list(cfg["prezzi_base_zone"].keys())
    df["zona"]= np.random.choice(nomi_zone, size=len(df), p=cfg["probabilita_zone"])


    #Servizio opzionale e surplus
    nomi_servizi= list(cfg["surplus_servizi"].keys())
    df["servizio_preferito"]= np.random.choice(nomi_servizi, size=len(df))
    surplus_servizio= df["servizio_preferito"].map(cfg["surplus_servizi"])


    #costo/prezzo finale
    prezzo_base_zona= df["zona"].map(cfg["prezzi_base_zone"])
    rumore= np.random.uniform(cfg["range_rumore_prezzo"][0], cfg["range_rumore_prezzo"][1], size=len(df))
    prezzo_richiesta= (prezzo_base_zona + surplus_servizio ) * rumore
    df["spesa_totale"]= (prezzo_richiesta * df["numero_richieste"]).round(2)


    #media spesa per richiesta
    df["media_spesa"]= (df["spesa_totale"] / df["numero_richieste"]).round(2)


    #data iscrizione
    oggi=date.today()
    iscrizione_giorni= np.random.randint(1, cfg["giorni_osservazione"], size=len(df))
    df["data_iscrizione"] = [(oggi - timedelta(days=int(g))).strftime("%Y-%m-%d") for g in iscrizione_giorni]


    #simulazione valori mancanti
    if cfg["n_valori_mancanti"] > 0:
        mask= np.random.choice(df.index, size=min(cfg["n_valori_mancanti"], len(df)), replace=False)
        df.loc[mask, "spesa_totale"]= np.nan
        df.loc[mask, "media_spesa"]= np.nan


    #ordinamento colonne
    colonne_finali= [
        "ID_Cliente", "data_iscrizione", "zona", "categoria", 
        "servizio_preferito", "numero_richieste", "giorni_ultimo_utilizzo",
        "spesa_totale", "media_spesa", "gruppo"
    ]
    df=df[colonne_finali]
    df.to_csv(cfg["percorso_output"], index=False)
    return df


if __name__ == "__main__":
    df = generazione_dataset(CONFIGURAZIONE_DEMO)
    print(f"[DEMO] Generati {len(df)} clienti -> {CONFIGURAZIONE_DEMO['percorso_output']}")
    print(df.head())




    






