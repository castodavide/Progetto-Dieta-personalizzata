# Definizione della classe Paziente
class Paziente:
    """
    Modella il paziente con i suoi dati anagrafici e clinici.
    Responsabile del calcolo del TDEE tramite la formula di Mifflin-St Jeor.
    """
    # Costruttore: inizializza tutti gli attributi del paziente
    # patologie=None gli oggetti mutabili come liste e dizionari non vanno mai usati come valori
    # di default nei parametri perché il valore di default viene creato una sola volta e condiviso
    # tra tutte le chiamate della funzione.
    # Si usa None come sentinella e si crea l'oggetto dentro il costruttore.
    def __init__(self, nome, peso, altezza, eta, sesso, obiettivo, attivita, patologie=None):
        self.nome = nome
        self.peso = peso
        # Correzione automatica dell' altezza: se inserita in metri (es. 1.80) la converte in cm (180)
        self.altezza = altezza if altezza > 3 else altezza * 100
        self.eta = eta
        self.sesso = sesso.upper()
        self.obiettivo = obiettivo.lower()
        self.attivita = float(attivita) # Il moltiplicatore LAF scelto dall'utente
      
        # Se patologie è None (ovvero l'utente non ha inserito nulla), inizializza una lista vuota 
        if patologie is None:
            patologie = []
        
        # Normalizzazione della lista patologie passata dal main al costruttore:
        # la list comprehension, racchiusa tra quadre [], opera come trasformazione su una lista già costruita.
        # Ogni elemento viene standardizzato in minuscoo (lower) e vengono rimossi valori vuoti (strip)
        self.patologie = [p.lower().strip() for p in patologie if p.strip()] # normalizzazione lista 


    def calcola_tdee(self):
        """
        Calcola il fabbisogno energetico giornaliero (TDEE).
        BMR: Metabolismo basale (calorie bruciate a riposo).
        LAF: Livello di attività fisica (moltiplicatore del BMR).
        """
        # Costante basata sul sesso per la formula di Mifflin-St Jeor
        sesso_mod = 5 if self.sesso == 'M' else -161
        
        # Calcolo del BMR (Basal Metabolic Rate)
        # Il metodo utilizza gli attributi dell'istanza 
        # per mantenere coerenza dello stato ed evitare duplicazione o disallineamento dei dati
        bmr = (10 * self.peso) + (6.25 * self.altezza) - (5 * self.eta) + sesso_mod
        
        # Calcolo del TDEE (Total Daily Energy Expenditure) usando il LAF dinamico
        tdee_base = bmr * self.attivita 
        
        # Applicazione del deficit/surplus calorico in base all'obiettivo
        if self.obiettivo == 'dimagrimento': 
            return tdee_base * 0.85  # Deficit del 15% per perdita grasso costante
        if self.obiettivo == 'massa': 
            return tdee_base * 1.15  # Surplus del 15% per costruzione muscolare
            
        return tdee_base # Mantenimento se l'obiettivo non è specificato correttamente