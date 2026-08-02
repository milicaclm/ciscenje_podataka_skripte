import pandas as pd
import openpyxl


class Podaci:

    def __init__(self, putanja, delim=None):
        self.originalna_putanja = putanja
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

    def sacuvaj_undo(self, naziv_fajla="undo.csv"):
        if self.df is not None:
            try:
                self.df.to_csv(naziv_fajla, index=False)
                print(f"[UNDO SIGURNOST] Automatska kopija sačuvana u: {naziv_fajla}")
            except Exception as e:
                print(f"[UNDO WARNING] Nije bilo moguće sačuvati undo fajl: {e}")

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

        try:
            if putanja_za_cuvanje.endswith(".csv"):
                self.df.to_csv(putanja_za_cuvanje, index=False, header=header)
            elif putanja_za_cuvanje.endswith(".json"):
                self.df.to_json(putanja_za_cuvanje, orient="records", indent=4)
            elif putanja_za_cuvanje.endswith(".xlsx") or putanja_za_cuvanje.endswith(".xls"):
                if self.originalna_putanja.endswith((".xlsx", ".xls")):
                    try:
                        wb = openpyxl.load_workbook(self.originalna_putanja)
                        ws = wb.active
                        for r_idx, row in enumerate(self.df.itertuples(index=False), start=2):
                            for c_idx, val in enumerate(row, start=1):
                                ws.cell(row=r_idx, column=c_idx).value = None if pd.isna(val) else val

                        # Uklanjanje starih/preostalih redova sa dna ako je očišćena tabela manja od originalne
                        if ws.max_row > (len(self.df) + 1):
                            ws.delete_rows(len(self.df) + 2, ws.max_row - len(self.df))
                        wb.save(putanja_za_cuvanje)


                    except Exception as openpyxl_err:
                        print(f"Očuvanje stilova nije uspelo ({openpyxl_err}), čuvam standardnim putem...")
                        self.df.to_excel(putanja_za_cuvanje, index=False, header=header)
                else:
                    self.df.to_excel(putanja_za_cuvanje, index=False, header=header)
            else:
                putanja_za_cuvanje += ".csv"
                self.df.to_csv(putanja_za_cuvanje, index=False, header=header)
                
            print(f"Podaci uspešno sačuvani u: {putanja_za_cuvanje}")
        except Exception as e:
            print(f"\n❌ GREŠKA PRI ČUVANJU FAJLA: {e}")
            print("Proverite da li je fajl otvoren u nekom drugom programu (npr. Excel-u) i pokušajte ponovo.\n")


