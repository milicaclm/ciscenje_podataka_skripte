import pandas as pd
import string
from tkinter import Tk
from tkinter.filedialog import askopenfilename
import tkinter as tk
from tkinter import filedialog

df = None

def prikaz():
    global df
    if df is not None:
        print(df.head())
    else:
        print("Podaci nisu učitani. Prvo pokrenite ucitaj_fajl().")


def ciscenje(duplikati, nedostajuce, samo_prazne, trim_polja):
    global df
    if df is not None:
        if trim_polja:
            df = df.apply(lambda x: x.str.strip() if x.dtype == "object" else x)
        if nedostajuce:
            df.dropna(how='all' if samo_prazne else 'any', inplace=True)
            df.dropna(axis=1, how='all', inplace=True)
        if duplikati:
            df.drop_duplicates(inplace=True)
        df.reset_index(drop=True, inplace=True)
        print("Podaci su očišćeni.")
    else:
        print("Podaci nisu učitani. Prvo učitajte fajl.")

import tkinter as tk
from tkinter import filedialog

def odaberi_fajl():
    putanja = filedialog.askopenfilename(
        filetypes=[("Excel files", "*.xlsx *.xls"), ("CSV files", "*.csv"), ("JSON files", "*.json")]
    )
    if putanja:
        putanja_entry.delete(0, tk.END)
        putanja_entry.insert(0, putanja)

def pokreni():
    global df
    putanja = putanja_entry.get()
    delim = delimiter_entry.get()
    if not putanja:
        print("Molimo izaberite fajl.")
        return
    
    try:
        if putanja.endswith(".csv"):
            df = pd.read_csv(putanja, sep=delim) if delim else pd.read_csv(putanja)
            print("Učitana CSV datoteka:", putanja)
        elif putanja.endswith(".json"):
            df = pd.read_json(putanja)
            print("Učitana JSON datoteka:", putanja)
        elif putanja.endswith(".xlsx") or putanja.endswith(".xls"):
            df = pd.read_excel(putanja)
            print("Učitana Excel datoteka:", putanja)
        else:
            print("Nepodržan format fajla.")
            return
            
        ciscenje(var_duplikati.get(), var_nedostajuce.get(), var_prazne.get(), var_trim.get())
        prikaz()
    except Exception as e:
        print(f"Greška: {e}")

root = tk.Tk()
root.title("Čišćenje Podataka")

# Putanja i pretraživanje
tk.Label(root, text="Putanja:").grid(row=0, column=0, sticky="w")
putanja_entry = tk.Entry(root, width=40)
putanja_entry.grid(row=0, column=1)
tk.Button(root, text="Pretraži...", command=odaberi_fajl).grid(row=0, column=2)

# Delimiter
tk.Label(root, text="Delimiter:").grid(row=1, column=0, sticky="w")
delimiter_entry = tk.Entry(root, width=10)
delimiter_entry.grid(row=1, column=1, sticky="w")

# Checkbox-ovi (True/False logika)
var_duplikati = tk.BooleanVar()
tk.Checkbutton(root, text="Ukloni duplikate", variable=var_duplikati).grid(row=2, column=0, columnspan=2, sticky="w")

var_nedostajuce = tk.BooleanVar()
tk.Checkbutton(root, text="Ukloni nedostajuće", variable=var_nedostajuce).grid(row=3, column=0, columnspan=2, sticky="w")

var_prazne = tk.BooleanVar()
tk.Checkbutton(root, text="Samo skroz prazne redove", variable=var_prazne).grid(row=4, column=0, columnspan=2, sticky="w")

var_trim = tk.BooleanVar()
tk.Checkbutton(root, text="Trimuj tekstualna polja", variable=var_trim).grid(row=5, column=0, columnspan=2, sticky="w")

# Dugme za izvršavanje
tk.Button(root, text="Pokreni čišćenje", command=pokreni).grid(row=6, column=0, columnspan=3, pady=10)

root.mainloop()
