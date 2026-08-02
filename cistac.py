import pandas as pd

class CiscenjePodataka:
    def __init__(self, podaci: pd.DataFrame):
        self.df = podaci


    def ciscenje(self, duplikati=False, nedostajuce=False, samo_prazne=False, trim_polja=False): 

        if self.df is None:
            raise ValueError("DataFrame nije učitan (None).")
        
        self.df_clean = self.df.copy()
        
        if trim_polja:
            self.df_clean = self.df_clean.map(lambda x: x.strip() if isinstance(x,str) else x)
        if nedostajuce:
            self.df_clean.dropna(axis=1, how='all', inplace=True)
            self.df_clean.dropna(how='all' if samo_prazne else 'any', inplace=True)
            
        if duplikati:
            self.df_clean.drop_duplicates(inplace=True)
            
        self.df_clean.reset_index(drop=True, inplace=True)
        return self.df_clean

    def prikaz(self):

        if self.df is not None:
            print(self.df.head())
        else:
            print("Nema podataka za prikaz.")


    def postupak_ciscenja(self):

        while (duplikati := input("Ukloniti duplikate? (da/ne): ").strip().lower() not in ['da', 'ne']):
            print("Molimo unesite 'da' ili 'ne'.")
        else:
            duplikati = duplikati == 'da'

        while (nedostajuce := input("Ukloniti nedostajuće vrednosti? (da/ne): ").strip().lower() not in ['da', 'ne']):
            print("Molimo unesite 'da' ili 'ne'.")
        else:
            nedostajuce = nedostajuce == 'da'
        
        if nedostajuce: 
            while (samo_prazne := input("Ukloniti samo prazne redove? (da/ne): ").strip().lower() not in ['da', 'ne']):
                print("Molimo unesite 'da' ili 'ne'.")
            else:
                samo_prazne = samo_prazne == 'da'

        while (trim_polja := input("Trimovati polja? (da/ne): ").strip().lower() not in ['da', 'ne']):
            print("Molimo unesite 'da' ili 'ne'.")
        else:
            trim_polja = trim_polja == 'da'

        self.df = self.ciscenje(duplikati=duplikati, nedostajuce=nedostajuce, samo_prazne=samo_prazne, trim_polja=trim_polja)





    

        
        