Approccio di clustering non supervisionato tramite K-Means per la segmentazione della clientela: caso applicativo nel settore NCC

Prototipo che genera dataset completamente casuale di clienti, li raggruppa
in base a caratteristiche comportamentali con un algoritmo di clustering non supervisionato (K-Means)
e mostra i risultati in una dashboard interattiva (Streamlit)

Struttura del prototipo

```
Clustering non supervisionato per servizio on-demand NCC/
|--- avvia_dashboard.bat  #avvia la dashboard con doppio click
|--- requirements.txt     #librerie python necessarie
|--- code/
|   |--- clustering.py                                          #codice che esegue il clustering K-Means
|   |--- configurazione_utils.py                                #titolo e modalità default
|   |--- dashboard.py                                           #dashboard (Streamlit) interattiva    
|   |--- generazione_dati.py                                    #codice di generazione del dataset casuale
|   |--- model.py                                               #assegna un cluster a un cliente dal terminale
|--- data/
|   |--- clienti.csv                                            #dataset generato in output da generazione_dati.py
|   |--- cluster_clienti.csv                                    #dataset con l'aggiunta della colonna cluster
|--- risultati/
|   |--- cluster_profili.csv                                    #profilo medio di ogni cluster
|   |--- features.pkl, modello_kmeans.pkl, scaler.pkl           #scikit-learn addestrato
|   |--- grafico_gomito.png                                     #grafico per il metodo del gomito
|   |--- Valore_Silhouette.png                                  #confronto silhouette tra i candidati
```


Requisiti

Python 3.12 o superiore
Le librerie elencate in requirement.txt


Installazione

Da un terminale aperto nella cartella del progetto:

```powershell
py -m pip install -r requirements.txt
```

Come eseguire

Seguire in ordine le istruzioni.
Dalla cartella principale del progetto:

1.Generare il dataset casuale
```powershell
py code\generazione_dati.py
```

questo crea data\clienti.csv: 450 clienti casuali e sintetici suddivisi in 4 comportamenti (assiduo,
occasionale, nuovo cliente, inattivo), compresi di zona, categoria di servizio, importo speso e
giorni dall'ultima richiesta.


2.Eseguire il clustering
```powershell
py code\clustering.py
```

Legge data/clienti.csv, normalizza, prova diversi cluster, seleziona il migliore candidato in base all'indice di silhouette,
salva in risultati/:
    . I grafici (gomito e silhouette);
    . Il profilo di ogni cluster (cluster_profili.csv);
    . Il modello addestrato (scaler.pkl, modello_kmeans.pkl, features.pkl);
    . Il modello esportato (modello.json);
    . Il dataset con la colonna cluster (data/cluster_clienti.csv).


3.Avviare la dashboard

Metodo A -- doppio click su avvia_dashboard.bat, nella cartella
del progetto. Apre automaticamente il browser sulla dashboard


Metodo B -- dal terminale:
```powershell
py -m streamlit run code\dashboard.py
```

La dashboard mostra:
    . Modalità attuale (Demo/Produzione);
    . Grafici (gomito, silhouette);
    . Distribuzione clienti nello spazio delle variabili
    . Numerosità e profilo di ogni cluster
    . Filtri per zona, categoria, data iscrizione e giorni dall'ultimo utilizzo
    . Modulo per assegnare un nuovo cliente a un cluster inserendo manualmente i dati


Per chiuderla basta chiudere la finestra del terminale



Caricare un file esterno:

Nella sidebar ("Dati" -> "Caricare file clienti (CSV)")
è possibile inserire un proprio file CSV senza modificare quello originariamente generato.

Vincolo di struttura:
il file inserito deve contenere le variabili usate dal modello (numero_richieste, spesa_totale, giorni_ultimo_utilizzo)
più zona e categoria per i filtri; data_iscrizione è facoltativa in quanto se non presente non sarà mostrata a schermo

Non vi è nessun vincolo sui valori: il file può presentare comportamenti diversi da quello demo.

Comportamento al caricamento:
    . Se il file non ha già una colonna cluster, viene calcolata in quanto il modello è già addestrato
    . Eventuali valori mancanti (null) saranno riempiti con la mediana della colonna
    . I grafici sono ricalcolati sul nuovo file da zero




Modalità Demo e Produzione

L'etichetta Demo/Produzione, presente sotto il titolo, riflette la modalità attuale:
resta "Demo finchè si usa il dataset generato nei primi passaggi, passa a "Produzione
nel momento in cui si carica un CSV esterno. Non si attiva manualmente è dedotta sulla base
di ciò che si sta visualizzando. Torna a "Demo" ricaricando la pagina o rimuovendo il file.

Titolo e modalità di default sono definiti in code/configurazione_utils.py (nella funzione
load_settings)


Note
    . I dati generati sono sintetici: nessuna informazione reale
    . La generazione ha un seed fisso (14) quindi i valori dei comportamenti
      sono sempre gli stessi; solo la colonna data_iscrizione cambia da un giorno 
      all'altro poichè calcolata a partire da data odirna
    . Anche il clustering ha seed fisso (42): a parità di dataset in ingresso,
      il risultato è riproducibile
    . La dashboard legge data/cluster_clienti.csv e i file in risultati/:
      ne consegue che se si vuole aggiornare il modello con dati diversi vanno rigenerati
      ogni volta come nei passaggi 1 e 2 modificando il seed
    . I grafici di gomito e silhouette sono ricalcolati al volo sul dataset usato attualmente
    . Il file model.py permette di assegnare un nuovo cliente a un cluster da terminale senza passare dalla dashboard
      il che può essere utile per verifiche rapide

```powershell
py code\model.py
```


