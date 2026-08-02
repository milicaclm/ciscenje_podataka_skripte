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

    def IQR_autlajeri(self, akcije: dict = None, prag=1.5):
        """
        Detektuje i obrađuje autlajere u numeričkim kolonama pomoću metode interkvartilnog opsega (IQR).

        Parametri:
        ----------
        akcije : dict, opciono
            Rečnik gde je ključ željena akcija nad autlajerima ('ukloni', 'označi', 'ograniči'),
            a vrednost lista naziva numeričkih kolona nad kojima se primenjuje ta akcija.
            
            Podržane akcije:
            - 'ukloni'  : Uklanja cele redove iz tabele koji sadrže autlajere u navedenim kolonama.
            - 'označi'  : Dodaje novu kolonu oblika '<kolona>_is_outlier' sa vrednostima True/False.
            - 'ograniči': Skraćuje (clip-uje) ekstremne vrednosti na donju i gornju IQR granicu.

        prag : float, podrazumevano 1.5
            Multiplikator IQR opsega za određivanje granica autlajera:
            - Donja granica = Q1 - (prag * IQR)
            - Gornja granica = Q3 + (prag * IQR)

        Primer korišćenja:
        ------------------
        >>> stat.IQR_autlajeri(akcije={
        ...     'ukloni': ['Cena'],
        ...     'označi': ['Starost'],
        ...     'ograniči': ['Popust']
        ... }, prag=1.5)
        """
        if not akcije:

            print("Nisu definisane akcije za obradu autlajera.")
            return

        for akcija, kolone in akcije.items():
            
            akcija_norm = akcija.lower().strip()
            for kolona in kolone:
                if kolona not in self.numeric_columns:
                    print(f"Kolona '{kolona}' nije numerička ili ne postoji. Preskačem...")
                    continue

                Q1 = self.podaci[kolona].quantile(0.25)
                Q3 = self.podaci[kolona].quantile(0.75)
                IQR = Q3 - Q1
                donja_granica = Q1 - prag * IQR
                gornja_granica = Q3 + prag * IQR

                autlajeri_mask = (self.podaci[kolona] < donja_granica) | (self.podaci[kolona] > gornja_granica)
                broj_autlajera = autlajeri_mask.sum()

                if akcija_norm in ['ukloni']:
                    # Uklanjanje redova koji sadrže autlajere
                    self.podaci.drop(self.podaci[autlajeri_mask].index, inplace=True)
                    self.podaci.reset_index(drop=True, inplace=True)
                    print(f"Kolona '{kolona}': uklonjeno {broj_autlajera} redova sa autlajerima.")

                elif akcija_norm in ['označi']:
                    # Kreiranje nove boolean kolone koja označava autlajere
                    nova_kolona = f"{kolona}_is_outlier"
                    self.podaci[nova_kolona] = autlajeri_mask
                    print(f"Kolona '{kolona}': dodata kolona '{nova_kolona}' ({broj_autlajera} označenih autlajera).")

                elif akcija_norm in ['ograniči']:
                    # Skraćivanje (clipping) autlajera na definisane granice
                    self.podaci[kolona] = self.podaci[kolona].clip(lower=donja_granica, upper=gornja_granica)
                    print(f"Kolona '{kolona}': ograničeno (skraćeno) {broj_autlajera} autlajera na granice [{donja_granica:.2f}, {gornja_granica:.2f}].")
                else:
                    print(f"Nepoznata akcija '{akcija}' za kolonu '{kolona}'. Podržane akcije: 'ukloni', 'označi', 'ograniči'.")


