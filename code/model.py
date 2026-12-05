"""
model.py
------------
Assegnazione di un nuovo cliente al cluster già addestrato
"""

import numpy as np


def predict_cluster(scaler, kmeans, valori, features=None):
    if features is not None and len(valori) != len(features):
        raise ValueError (f"Attesi {len(features)} valori ({features}), ricevuti {len(valori)}")

    X_nuovo = np.array([valori])
    X_scaled = scaler.transform(X_nuovo)
    cluster = kmeans.predict(X_scaled)[0]
    return int(cluster)



if __name__ == "__main__":
    import joblib
    scaler = joblib.load("risultati/scaler.pkl")
    kmeans = joblib.load("risultati/kmeans_model.pkl")
    features = joblib.load("risultati/features.pkl")
    print(f"Features attese, in ordine: {features}")
    cliente_esempio = {"numero_richieste": 12, "spesa_totale": 450, "giorni_ultimo_utilizzo": 7}
    valori = [cliente_esempio[nome] for nome in features]
    esempio = predict_cluster(scaler, kmeans, valori)
    print(f"Nuovo cliente esempio -> Cluster {esempio}")
    