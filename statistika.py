import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

class Statistika:

    def __init__(self, podaci: pd.DataFrame, numeric_columns=None, categorical_columns=None):
        self.podaci = podaci
        self.numeric_columns = self.podaci.drop(columns=self.categorical_columns).columns.to_list() if numeric_columns is None and categorical_columns is not None else numeric_columns or podaci.select_dtypes(include='number').columns.tolist()
        self.categorical_columns = self.podaci.drop(columns=self.numeric_columns).columns.to_list() if categorical_columns is None and numeric_columns is not None else categorical_columns or podaci.select_dtypes(include='object').columns.tolist()

        self.opisna_statistika_numerickih = self.podaci[self.numeric_columns].describe()
        self.korelaciona_matrica = self.podaci[self.numeric_columns].corr()

        self.distribucija_kategorickih = {kolona: self.podaci[kolona].value_counts() for kolona in self.categorical_columns}
        self.opisna_statistika_kategorickih = {kolona: self.podaci[kolona].describe() for kolona in self.categorical_columns}

    def prikazi_opisnu_statistiku(self):
        print("Opisna statistika numeričkih kolona:")
        print(self.opisna_statistika_numerickih)
        print("\nOpisna statistika kategorijskih kolona:")
        for kolona, statistika in self.opisna_statistika_kategorickih.items():
            print(f"\nKolona: {kolona}")
            print(statistika)

    def prikazi_korelacionu_matricu(self):
        print("Korelaciona matrica numeričkih kolona:")
        print(self.korelaciona_matrica)

    def prikazi_distribuciju_kategorickih(self):
        print("Distribucija kategorijskih kolona:")
        for kolona, distribucija in self.distribucija_kategorickih.items():
            print(f"\nKolona: {kolona}")
            print(distribucija)

    def ukloni_outlayere(self):
        for kolona in self.numeric_columns:
            Q1 = self.podaci[kolona].quantile(0.25)
            Q3 = self.podaci[kolona].quantile(0.75)
            IQR = Q3 - Q1
            donja_granica = Q1 - 1.5 * IQR
            gornja_granica = Q3 + 1.5 * IQR
            autlajeri = lambda donja_granica, gornja_granica: (self.podaci[kolona] < donja_granica) | (self.podaci[kolona] > gornja_granica)
            self.podaci[kolona] = self.podaci[kolona].clip(lower=donja_granica, upper=gornja_granica)
            print(f"Kolona '{kolona}': uklonjeno {autlajeri(donja_granica, gornja_granica).sum()} autlajera.")

    


        
  