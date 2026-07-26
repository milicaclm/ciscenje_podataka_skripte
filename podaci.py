import pandas as pd


class Podaci:

    
    def __init__(self, putanja, delim=None):
        if putanja.endswith(".csv"):
            self.df = pd.read_csv(putanja, sep=delim) if delim else pd.read_csv(putanja)
        elif putanja.endswith(".json"):
            self.df = pd.read_json(putanja)
        elif putanja.endswith(".xlsx") or putanja.endswith(".xls"):
            self.df = pd.read_excel(putanja)
        else:
            raise ValueError("Nepodržan format fajla. Podržani formati su CSV, JSON i Excel.")
        
        self.kolone_object = self.df.select_dtypes(include=['object']).columns.tolist()
        print(f"Kolone tipa 'object': {self.kolone_object}")

    def prikaz(self):
        if self.df is not None:
            print(self.df.head())
        else:
            print("Nema podataka za prikaz.")

    def sacuvaj(self, putanja_za_cuvanje, bez_zaglavlja=False):
        if self.df is None:
            print("Nema podataka za čuvanje.")
            return

        header = not bez_zaglavlja

        if putanja_za_cuvanje.endswith(".csv"):
            self.df.to_csv(putanja_za_cuvanje, index=False, header=header)
        elif putanja_za_cuvanje.endswith(".json"):
            self.df.to_json(putanja_za_cuvanje, orient="records", indent=4)
        elif putanja_za_cuvanje.endswith(".xlsx") or putanja_za_cuvanje.endswith(".xls"):
            self.df.to_excel(putanja_za_cuvanje, index=False, header=header)
        else:
            # Ako ekstenzija nije navedena, podrazumevano čuvamo kao CSV
            putanja_za_cuvanje += ".csv"
            self.df.to_csv(putanja_za_cuvanje, index=False, header=header)
            
        if bez_zaglavlja:
            print(f"Podaci uspešno sačuvani BEZ zaglavlja (samo redovi podataka) u: {putanja_za_cuvanje}")
        else:
            print(f"Podaci uspešno sačuvani u: {putanja_za_cuvanje}")
