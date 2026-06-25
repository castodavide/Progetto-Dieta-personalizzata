import pandas as pd

class NutriEngine:
    
    """
    CLASSE NutriEngine responsabile di:
     1. Caricare e preparare il database alimentare (CSV)
     2. Filtrare gli alimenti in base alle patologie (vincoli assoluti)
     3. Generare il piano settimanale
     4. Esportare il piano in HTML
    """

    def __init__(self, alimenti_csv):
        # Carica il DataFrame in memoria: rimane disponibile per tutta la vita dell'oggetto
        self.df = pd.read_csv(alimenti_csv)

        # Normalizza la colonna Note: rimuove spazi e porta in minuscolo 
        # per confronti case-insensitive coerenti nei filtri di esclusione
        self.df['Note'] = self.df['Note'].fillna('normale').str.strip().str.lower()
    

    def filtra_db(self, paziente):

        """
        METODO: filtra_db -> filtra il database degli alimenti 
          -> Filtro categorico (booleano, esclusione assoluta):
          -> celiachia, lattosio, colon irritabile
          -> rimuove righe dal DataFrame
        """
        # Copia del DataFrame originale: evita modifiche permanenti ai dati sorgente
        temp_df = self.df.copy()
        # Lista delle patologie immesse in input, normalizzate in minuscolo e pulite da spazi vuoti
        pat_list = [p.lower().strip() for p in paziente.patologie]


        # FILTRI DI ESCLUSIONE ALIMENTARE
        # Il DataFrame viene progressivamente filtrato eliminando alimenti non compatibili con le patologie del paziente.
        # Ogni filtro agisce sulle righe del dataset (colonna 'Note').
        
        # Filtro celiachia
        if 'celiachia' in pat_list:
            temp_df = temp_df[temp_df['Note'] != 'glutine']
        else:
            temp_df = temp_df[temp_df['Note'] != 'solo_celiaci']
            
        # Filtro intolleranza al lattosio
        if 'lattosio' in pat_list:
            temp_df = temp_df[temp_df['Note'] != 'lattosio']
        else:
            temp_df = temp_df[temp_df['Note'] != 'solo_lattosio']
            
        # Filtro Colon irritabile
        if 'colon irritabile' in pat_list:
            temp_df = temp_df[temp_df['Note'] != 'legumi_interi']
            
        return temp_df

    # METODO: calcola_grammi
    def calcola_grammi(self, row, kcal, max_gr=None):
        """
        Determina la grammatura di un alimento dato un target calorico.
        - Dosi fisse per yogurt (150g) e latte (200ml)
        - Calcolo dinamico arrotondato a multipli di 5 g per alimento e porzione
        - Tetto massimo opzionale (max_gr)--> dipende dall'obiettivo prefissato
        """

        if row['Calorie'] <= 0: 
            return 0 # se l'alimento ha calorie nulle o negative non ha senso calcolare, ritorna 0
        
        # legge il nome dell'alimento in minuscolo per confronti case-insensitive
        nome = row['Nome'].lower()
        
        # yogurt e latte hanno dose fissa indipendente dal target calorico
        if 'yogurt' in nome: 
            return 150 # dose fissa 150g
        
        if 'latte' in nome: 
            return 200 # dose fissa 200ml
        
        # row['Calorie'] rappresenta le kcal per 100g (dato da tabelle CREA nel CSV)
        # cerco quanti grammi contengono esattamente le kcal del target di pasto
        gr_precisi = (kcal / row['Calorie']) * 100

        # applichiamo la regola della cinquina: le porzioni devono essere multipli di 5
        # per praticità nella pesatura in cucina (es. 53g -> 55g, 47g -> 45g)
        gr = int(5 * round(gr_precisi / 5))
        
        # Clipping su limite superiore della grammatura (gr): se il risultato viola la porzione massima                  
        # consentita (max gr), impone il massimo previsto e non il risultato del calcolo precedente
        # il tetto dipende dall'obiettivo: es. 75g pasta in dimagrimento, 150g in massa
        if max_gr and gr > max_gr: return max_gr

        # restituisce la grammatura finale arrotondata
        return gr

        """
        STRUTTURA DATI — piano_settimanale
        Costruita dal metodo genera_settimana(), restituita insieme a target_die.

        piano_settimanale : dict[str, list[dict[str, str]]]
        │
        ├── chiave → nome_giorno : str
        │            (es. "Lunedì", "Martedì", ...)
        │
        └── valore → lista di 5 dizionari (uno per ogni pasti_giornalieri)
                │
                ├── dizionario pasto : dict[str, str]
                │
                │   {
                │       "Pasto" : str  # etichetta del pasto
                │                     # valori possibili:
                │                     # "Colazione" | "Spuntino" | "Pranzo" | "Merenda" | "Cena"
                │
                │       "Desc"  : str  # descrizione del menu del pasto
                │                     # (combinazione degli alimenti selezionati)
                │   
                │       "Dose"  : str  # quantità finali formattate (g / ml)
                │                     # es: "200ml + 80g + 150g"
                │   }
                │
                ├── dizionario pasto
                ├── dizionario pasto
                ├── dizionario pasto
                └── dizionario pasto
        """

    # METODO: genera_settimana
    def genera_settimana(self, paziente):

        """
        Costruisce il piano alimentare completo per 7 giorni.
        Ogni giorno include 5 pasti con queste percentuali caloriche:
          - Colazione: 15% | Spuntino: 3-5% | Pranzo: 30%
          - Merenda: 3-5%  | Cena: 25%

        Gli alimenti vengono filtrati in modo CATEGORICO:
        escludendo le righe dal DataFrame in base alle etichette
        presenti nella colonna 'Note' (es. glutine, lattosio, legumi_interi)
        """
        
        # Ottengo il DataFrame filtrato
        db = self.filtra_db(paziente)
        # Calcola il TDEE del paziente ricevuto come parametro forbmale del metodo
        target_die = paziente.calcola_tdee()
    
        # Iterabile per enumerate(): usato per generare i 5 pasti (5 dizionari in lista)
        # che costituiscono il valore associato a ciascun giorno in piano_settimanale
        giorni_settimana = ["Lunedì", "Martedì", "Mercoledì", "Giovedì", "Venerdì", "Sabato", "Domenica"]
        
        # Variabile booleana
        is_massa = paziente.obiettivo == 'massa' # true se la condizione a destra è verificata
 
        # Definiamo i tetti massimi in base all'obiettivo (Dimagrimento vs Massa)
        max_p = 150 if is_massa else 75    # Pasta: 75g in dimagrimento
        max_c = 450 if is_massa else 200    # Patate: 200g in dimagrimento
        max_pane = 150 if is_massa else 50  # Pane: 50g in dimagrimento
        max_bisc = 100 if is_massa else 40  # Biscotti: 40g in dimagrimento

        # Applico una maschera booleana sulla colonna 'Sottocategoria' del DataFrame
        # per selezionare esclusivamente le righe che soddisfano la condizione.
        # Dal DataFrame filtrato estraggo la sola colonna 'Nome', ottenendo una
        # Pandas Series monodimensionale. Infine, tramite il metodo .tolist(),
        # converto i valori della Series in una lista nativa Python.
        #
        # NB: vedi punto 1. COLAZIONE nel ciclo di generazione del piano.
        liq_list = db[db['Sottocategoria'] == 'liquido']['Nome'].tolist()
        sol_list = db[db['Sottocategoria'] == 'solido']['Nome'].tolist()

        # Inizializza un dizionario vuoto che rappresenta il piano settimanale.
        piano_settimanale = {} # Le chiavi (k): giorni della settimana, valori (v) liste dei pasti giornalieri.

        for i, nome_giorno in enumerate(giorni_settimana):

            """
            enumerate(giorni_settimana) associa ad ogni elemento della lista una coppia (indice, valore).
            i → indice numerico (0 - 6) usato per logiche di rotazione e alternanza
            nome_giorno → stringa del giorno (es. "Lunedì"), usata come chiave del dizionario finale
        
            ad ogni i-esima iterazione il ciclo compila i pasti del giorno i-esimo
            e li inserisce in piano_settimanale: dizionario che mappa
            nome_giorno (chiave) → lista dei pasti del giorno (valore)
            """
            # creo una lista vuota dei pasti, durante la giornata
            pasti_giornalieri = []

            """
            # 1. COLAZIONE — 15% del target giornaliero (quota calorica)
            # Consente di alternare tipologia di colazione tra liquida (l) e solida(s)
            """
            # LIQUIDO: modulo ciclico → filtra DataFrame → estrae riga come Series
            # nome_liq: elemento di liq_list indicizzato in modo circolare (0-6)
            # per garantire l'alternanza del liquido della colazione sui 7 giorni
            nome_liq = liq_list[i % len(liq_list)] # estraggo ciclicamente (op.modulo) dalla lista liquidi

            # una volta estratto il nome, filtro il DataFrame cercando le righe
            # dove la feature 'Nome' == nome_liq
            # .iloc[0] estrae la prima riga come Series (valori nutrizionali completi)
            l_row = db[db['Nome'] == nome_liq].iloc[0]     # filtra e estrae la riga

            # SOLIDO: stessa logica di LIQUIDO
            nome_sol = sol_list[i % len(sol_list)]         # nome ciclico dalla lista solidi
            s_row = db[db['Nome'] == nome_sol].iloc[0]  # filtra e estrae la riga

            # calcola_grammi() calcola le grammature in base al target calorico
            # l_row: dose fissa (0) → restituisce 200ml o 150g per latte/yogurt
            g_l = self.calcola_grammi(l_row, 0)
            # s_row: dose variabile → 10% TDEE come target, con tetto massimo max_bisc
            g_s = self.calcola_grammi(s_row, target_die * 0.10, max_gr=max_bisc)

             # aggiungo il dizionario relativo al pranzo, alla lista pasti_giornalieri relativo a nome_giorno  
            pasti_giornalieri.append({ 
                "Pasto": "Colazione",
                "Desc" : f"{l_row['Nome']} + {s_row['Nome']}",
                "Dose" : f"{g_l}g/ml + {g_s}g"
            })

            """
            # 2. SPUNTINO — 3-5% TDEE
            """
            # filtro il DataFrame per sottocategoria -> ottengo i subset di frutta e frutta secca
            f_s = db[db['Sottocategoria'] == 'frutta'].sample(n=1).iloc[0]
            fs_s = db[db['Sottocategoria'] == 'frutta_secca'].sample(n=1).iloc[0]
            
            # grammatura frutta secca: 5% TDEE in massa, 3% in dimagrimento
            g_fs_s = self.calcola_grammi(fs_s, target_die * (0.05 if is_massa else 0.03))

            # aggiungo il dizionario relativo allo spuntino, alla lista pasti_giornalieri relativo a nome_giorno  
            # -> dose frutta fissa 150g, frutta secca variabile
            pasti_giornalieri.append({"Pasto": "Spuntino", 
                                      "Desc": f"{f_s['Nome']} + {fs_s['Nome']}", 
                                      "Dose": f"150g + {g_fs_s}g"
            })

            """
            3. PRANZO — 30% TDEE
            Logica ibrida: override deterministico per colon irritabile (Lun/Mer/Ven: pasta di legumi fissa).
            Per i restanti casi: estrazione degli alimenti tramite filtraggio categoriale 
            del database, mantenendo una ripartizione fissa 50/50 tra carboidrati e proteine.
            """

            # 3. PRANZO (30% del target giornaliero)
            kcal_p = target_die * 0.30

            # normalizza le patologie del paziente (da paziente.patologie) in minuscolo per garantire 
            # confronti case-insensitive coerenti nei blocchi condizionali del motore nutrizionale
            pat_list_lower = [p.lower() for p in paziente.patologie]

            # Rotazione speciale per Colon Irritabile (Lunedì, Mercoledì, Venerdì)
            if nome_giorno in ["Lunedì", "Mercoledì", "Venerdì"] and 'colon irritabile' in pat_list_lower:
                # questo blocco condizionale serve a variare il primo a giorni alterni, elimina il secondo
                # pasta di legumi: fonte proteica + fibra, tollerata nel colon irritabile 
                # filtro diretto per nome → non serve campionamento
                pasta_l = db[db['Nome'] == 'Pasta di Legumi'].iloc[0]

                g_pl = self.calcola_grammi(pasta_l, kcal_p, max_gr=max_p)

                # aggiungo il dizionario relativo al pranzo, alla lista pasti_giornalieri relativo a nome_giorno pari  
                pasti_giornalieri.append({"Pasto": "Pranzo", 
                                          "Desc": "Pasta di Legumi + Verdure", 
                                          "Dose": f"{g_pl}g + 200g"
                })
            else: # per tutte le altre casistiche (senza colon irritabile o giorni dispari):

                # Estrae casualmente tramite sample() un carboidrato e una fonte proteica 
                # filtrando il database per sottocategoria
                carbo = db[(db['Sottocategoria'] == 'primo') | (db['Nome'] == 'Patate')].sample(n=1).iloc[0]

                # .isin() filtra le categorie proteiche indicate,
                # .sample(n=1) estrae casualmente un alimento dal sottoinsieme ottenuto
                sec = db[db['Sottocategoria'].isin(['secondo', 'uovo', 'tonno', 'secondo_legume'])].sample(n=1).iloc[0]

                # Ripartizione 50/50 tra grammatura dei carboidrati e delle proteine nel piatto
                g_c = self.calcola_grammi(carbo, kcal_p * 0.5, max_gr=(max_c if 'Patate' in carbo['Nome'] else max_p))
                g_s_p = self.calcola_grammi(sec, kcal_p * 0.5, max_gr=200)

                # aggiungo il dizionario relativo al pranzo alla lista pasti_giornalieri relativo a nome_giorno dispari
                pasti_giornalieri.append({"Pasto": "Pranzo", 
                                          "Desc": f"{carbo['Nome']} + {sec['Nome']} + Verdura", 
                                          "Dose": f"{g_c}g + {g_s_p}g + 200g"
                })

            """
            4. MERENDA — 3-5% TDEE - Stessa logica dello spuntino, dose frutta ridotta a 100g
            """
            # Filtra il DataFrame per sottocategoria ed estrae casualmente (sample) 
            # una riga per la frutta e una per la frutta secca, convertendole in Series (.iloc[0])
            f_m = db[db['Sottocategoria'] == 'frutta'].sample(n=1).iloc[0]
            fs_m = db[db['Sottocategoria'] == 'frutta_secca'].sample(n=1).iloc[0]

             # Calcola la grammatura della frutta secca usando un operatore ternario inline:
            # 5% del TDEE per la fase di massa, altrimenti 3%
            g_fs_m = self.calcola_grammi(fs_m, target_die * (0.05 if is_massa else 0.03))
            pasti_giornalieri.append({"Pasto": "Merenda", 
                                      "Desc": f"{f_m['Nome']} + {fs_m['Nome']}", 
                                      "Dose": f"100g + {g_fs_m}g"
            })

            """
            # 5. CENA — 25% TDEE
            # Sabato → cena libera
            # Giorni pari → pesce, giorni dispari → secondo
            # Ripartizione 70/30 tra proteina e carboidrato alternativo
            """
            if nome_giorno == "Sabato":
                # cena libera il sabato, nessun calcolo necessario
                pasti_giornalieri.append({"Pasto": "Cena", "Desc": "CENA LIBERA", "Dose": "-"})
            else:
                kcal_c = target_die * 0.25
                
                # Pesce alternato: scompattamento logica giorni pari/dispari
                if i % 2 == 0: 
                    # i pari (0, 2, 4, 6) -> Lunedì, Mercoledì, Venerdì, Domenica
                    # Filtra solo la categoria 'Pesce' ed estrae un record casuale
                    sec_c = db[db['Categoria'] == 'Pesce'].sample(n=1).iloc[0]
                else: 
                    # i dispari (1, 3, 5) -> Martedì, Giovedì, Sabato
                    # Filtra per la sottocategoria 'secondo' ed estrae un record casuale
                    sec_c = db[db['Sottocategoria'] == 'secondo'].sample(n=1).iloc[0]
                
                # Estrazione del carboidrato alternativo per gironi dispari rimanenti
                car_c = db[db['Sottocategoria'] == 'carbo_alternativo'].sample(n=1).iloc[0]
                
                # calcolo delle grammature attraverso funzione calcola_grammi
                g_s_c = self.calcola_grammi(sec_c, kcal_c * 0.7, max_gr=200)
               
                # Determina il limite massimo di grammi per il carboidrato alternativo in base al tipo (patate vs pane)
                if 'Patate' in car_c['Nome']:
                    max_gr_carbo = max_c
                else:
                    max_gr_carbo = max_pane

                # Calcolo quota calorica destinata ai carboidrati (30% del pasto)
                kcal_carbo = kcal_c * 0.3

                # Conversione kcal -> grammi per il carboidrato selezionato
                g_ca_c = self.calcola_grammi(car_c, kcal_carbo, max_gr=max_gr_carbo)
                
                pasti_giornalieri.append({"Pasto": "Cena", 
                                          "Desc": f"{sec_c['Nome']} + {car_c['Nome']} + Verdura", 
                                          "Dose": f"{g_s_c}g + {g_ca_c}g + 200g"
                })

            piano_settimanale[nome_giorno] = pasti_giornalieri
        # Il metodo genera_settimana restituisce una tupla contenente:
        # 1. piano_settimanale: dizionario con il piano alimentare strutturato per giorni
        # 2. target_die: valore numerico del fabbisogno calorico giornaliero (TDEE)
        return piano_settimanale, target_die

        
    def esporta_html(self, piano_settimanale, target, pz):
        """
        METODO: esporta_html
        Genera un report visivo della dieta settimanale in formato HTML.
        
        Logica di funzionamento:
         1. Inizializza la struttura base HTML e definisce lo stile CSS (layout e tabelle)
         2. Inserisce l'intestazione con i metadati clinici del paziente (Kcal, Obiettivo)
         3. Cicla sul dizionario del piano per costruire tabelle dinamiche (giorno per giorno)
         4. Salva il file risultante sul disco con encoding UTF-8 per supportare i caratteri accentati
        """

        # Inizializzazione della stringa HTML: definisce la struttura del documento e lo stile CSS
        # I doppi apici e le doppie graffe {{ }} sono necessari per evitare conflitti con le f-string di Python
        html = f"""
        <html>
        <head>
            <style>
                body {{
                    font-family: Arial;
                    margin: 30px;
                }}

                h1 {{
                    text-align: center;
                }}

                .info {{
                    text-align: center;
                    margin-bottom: 20px;
                }}

                table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin-bottom: 20px;
                }}

                th, td {{
                    border: 1px solid black;
                    padding: 8px;
                }}

                th {{
                    background-color: #eeeeee;
                }}

                .giorno {{
                    background-color: #dddddd;
                    font-weight: bold;
                    padding: 10px;
                    margin-top: 20px;
                }}
            </style>
        </head>

        <body>

            <h1>DIETA SETTIMANALE: {pz.nome}</h1>

            <div class="info">
                <p>
                    Target: ~{target:.0f} kcal/die |
                    Obiettivo: {pz.obiettivo.upper()}
                </p>
                <p>
        Patologie: {', '.join(pz.patologie) if pz.patologie else 'Nessuna'}
                </p>
            </div>
        """

        # ITERAZIONE PRINCIPALE: Cicla sul dizionario 'piano' estratto da genera_settimana()
        # giorno -> chiave (stringa, es. "Lunedì")
        # pasti  -> valore (lista di 5 dizionari contenenti i dati dei singoli pasti)
        for giorno, pasti in piano_settimanale.items():

            # Concatenazione dinamica: crea un blocco separatore per il giorno corrente
            # e apre la struttura della tabella per i pasti giornalieri
            html += f"""
            <div class="giorno">{giorno}</div>

            <table>
                <tr>
                    <th>Pasto</th>
                    <th>Descrizione</th>
                    <th>Dose</th>
                </tr>
            """

            # SOTTO-CICLO: Itera sui 5 pasti del giorno corrente (Colazione -> Cena)
            # p rappresenta il singolo dizionario del pasto con chiavi: 'Pasto', 'Desc', 'Dose'
            for p in pasti:

                # Genera una riga della tabella (<tr>) estraendo i valori protetti del menu
                html += f"""
                <tr>
                    <td>{p['Pasto']}</td>
                    <td>{p['Desc']}</td>
                    <td>{p['Dose']}</td>
                </tr>
                """

            # Chiusura del tag tabella una volta inseriti tutti e 5 i pasti del giorno corrente
            html += "</table>"

        # Chiusura dei tag principali del corpo del documento HTML
        html += """
        </body>
        </html>
        """

        # Definizione del path di output: genera un nome file personalizzato basato sul nome del paziente
        output_path = f"Dieta_{pz.nome}.html"

        # File I/O: Scrittura del file su disco
        # encoding="utf-8" garantisce la corretta formattazione dei giorni (es. Lunedì, Martedì)
        with open(output_path, "w", encoding="utf-8") as file:
            file.write(html)

        # Restituisce il percorso del file generato come stringa per la conferma nel main()
        return output_path