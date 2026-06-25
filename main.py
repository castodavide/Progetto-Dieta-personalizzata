"""
Importazione delle classi dai moduli esterni per rendere disponibili nel main:
    1. Paziente  (models.py)  → gestione dati anagrafici e calcolo TDEE
    2. NutriEngine (engine.py) → logica dietetica, scoring, generazione piano e output
Architettura modulare: main.py si occupa solo dell'interfaccia utente
"""
from models import Paziente
from engine import NutriEngine

def main():
    # Stampa l'intestazione dell'interfaccia testuale e separatore visivo
    print("="*45)
    print("   NUTRI-SYSTEM PRO 2026 - Piano Alimentare Personalizzato")
    print("="*45)

    # Esegue un try, ovvero gestiamo eventuali errori buit-in di python, attraverso un try/except
    # in modo che eventuali errori in questa fae del programma non blocchino l'esecuzione
    try:
        # Richiede a video gli attributi (dati) del paziente
        nome = input("Nome: ")
        peso = float(input("Peso (kg): ")) # casting a float 
        altezza = float(input("Altezza (cm): "))
        eta = int(input("Età: ")) # casting a intero   
        sesso = input("Sesso (M/F): ").strip().upper()
        obi = input("Obiettivo (dimagrimento/massa - per mantenimento premi Invio): ").strip().lower() 
        
        # Richiede a video LAF: moltiplicatore del BMR per il calcolo del TDEE
        print("\n--- Livello di Attività Fisica (LAF) ---")
        print("1.2   - Sedentario")
        print("1.375 - Leggero")
        print("1.55  - Moderato")
        print("1.725 - Intenso")
        laf = input("Inserisci valore LAF: ")
        
        # Richiede a video eventuali patologie: se vuota il paziente non ha vincoli dietetici
        print("\n--- Patologie ---")
        print("Opzioni: celiachia, lattosio, colon irritabile")
        input_pat = input("Inserisci (separate da virgola) o premi Invio: ")

        # Costruzione della lista 'pat' con List Comprehension:
        # - .split(",") trasforma la singola stringa di input in un iterabile (lista di token).
        # - Itero sui token applicando .strip() per rimuovere gli spazi vuoti accidentali.
        # - La normalizzazione in minuscolo è già prevista dalla classe in models.py 
        pat = [p.strip() for p in input_pat.split(",")] if input_pat else []

        # Gestione dell'intero flusso del programma in modo sequenziale:
     
        # 1. Creazione dell'oggetto Paziente
        # Viene creato l’oggetto Paziente con i relativi attributi e  valori inseriti da input vengono passati al costruttore.
        # La variabile 'pz' contiene un riferimento all’oggetto creato, l'oggetto e attributi sono allocati dinamicamente nella heap.
        pz = Paziente(nome, peso, altezza, eta, sesso, obi, laf, pat)

        # 2. Inizializzazione del motore NutriEngine: viene creato l’oggetto NutriEngine,
        # che carica il database alimentare (alimenti.csv) in memoria.
        eng = NutriEngine("alimenti.csv")
        
        # 3. Genera il piano settimanale: restituisce il dizionario e il TDEE calcolato per il paziente
        piano, kcal = eng.genera_settimana(pz)

        # 4. Esportazione del piano in HTML
        # Il metodo esporta_html genera un file HTML utilizzando piano, kcal e dati del paziente.
        f = eng.esporta_html(piano, kcal, pz)
        
        # 5. Stampa il riepilogo finale, in caso di esecuzione terminata con successo
        print("\n" + "-"*45)
        print(f"[REPORT] Target: ~{kcal:.0f} kcal/die")
        print(f"[SUCCESS] HTML '{f}' generato con successo!")
        print("-" * 45)

    except Exception as e:
        # cattura qualsiasi tipo di errore built-in di python non gestito e lo stampa
        # evita che il programma si blocchi
        print(f"\n[ERRORE] {e}")

# -> NB: ENTRY POINT DELL’APPLICAZIONE
# Python distingue tra esecuzione diretta e import del modulo tramite __name__
# Se il file viene eseguito direttamente → __name__ = "__main__"
# Se viene importato -> __name__ = nome del file (modulo)
#
# Questa condizione garantisce che main() venga eseguita solo come avvio del programma
# e non quando il file viene riutilizzato come modulo in altri script

if __name__ == "__main__":
    main()