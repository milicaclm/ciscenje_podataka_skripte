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

    