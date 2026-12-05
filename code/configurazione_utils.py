"""
configurazione_utils.py
----------------------------
Salva e riprende le impostazioni salvate nella configurazione: Demo/Produzione,
titolo dashboard, configurazione dati.

Le preferenze sono salvate in un file JSON in modo da salvarsi anche se si chiude e riapre il browser
"""

import os
from generazione_dati import CONFIGURAZIONE_DEMO

PATH_IMPOSTAZIONI = os.path.join ( os.path.dirname (os.path.abspath (__file__)), "..", "risultati", "impostazioni_app.json")


#impostazioni di partenza, default finchè l'utente non cambia modalità
DEFAULT_SETTINGS = {
    "modalita" : "demo",
    "titolo_dashboard" : "Approccio di Clustering non supervisionato per la segmentazione della clientela caso applicativo nel settore NCC",
}



def load_settings():
    """Carica le impostazioni di default della dashboard"""
    return dict(DEFAULT_SETTINGS)








