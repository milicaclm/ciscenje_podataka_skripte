import pandas as pd
from pandas.api.types import infer_dtype
from pydantic import BaseModel, ValidationError, validator
from rapidfuzz import fuzz, process
import threading

class Popravka:

    #otkrij i dodeli tipove kolonama
    def __init__(self, podaci: pd.DataFrame):
        self.podaci = podaci
        self.recnik_klastera = {}
        self.recnik_ostalih = {}
        self.pripremljni_za_popravku = False
    
    
    def otkrivanje_pogresnih_funkcija(self, **funkcije):
        if not all(kolona in self.podaci.columns for kolona in funkcije.keys()):
            raise ValueError("Jedna ili više kolona ne postoje u DataFrame-u.")
        procenti = dict()
        procenti.keys = funkcije.keys
        for kolona, funkcija in funkcije.items():
            if kolona in self.podaci.columns:
                originalne_vrednosti = self.podaci[kolona].copy()
                self.podaci[kolona] = self.podaci[kolona].apply(funkcija)
                broj_izmena = (originalne_vrednosti != self.podaci[kolona]).sum()
                procenat_izmena = (broj_izmena / len(self.podaci)) * 100
                print(f"Kolona '{kolona}': {broj_izmena} izmena ({procenat_izmena:.2f}%)")
                procenti[kolona] = procenat_izmena
        return procenti


    def napravi_klastere(self, *kolone, prag_slicnosti=75):
        for kolona in kolone:
            if kolona not in self.podaci.columns:
                raise ValueError(f"Kolona '{kolona}' ne postoji u DataFrame-u.")
            neobradjeni = set(self.podaci[kolona].dropna().unique())
            skupljeni_klasteri = []
            ostale_vrednosti = []

            while neobradjeni:
                sidro = list(neobradjeni)[0]
                
                slicni = process.extract(sidro, neobradjeni, score_cutoff=prag_slicnosti)
                
                clanovi_klastera = [rezultat[0] for rezultat in slicni]
                
                if len(clanovi_klastera) > 1:
                    skupljeni_klasteri.append({
                        "glavna_vrednost": sidro, 
                        "slicne_varijacije": clanovi_klastera
                    })
                else:
                    ostale_vrednosti.append(sidro)
                
                neobradjeni -= set(clanovi_klastera)
            
            self.recnik_klastera[kolona] = skupljeni_klasteri
            self.recnik_ostalih[kolona] = ostale_vrednosti


    
    def popravi_vrednosti(self):
        for kolona, klasteri in self.recnik_klastera.items():
            for klaster in klasteri:
                glavna_vrednost = klaster["glavna_vrednost"]
                slicne_varijacije = klaster["slicne_varijacije"]
                self.podaci[kolona] = self.podaci[kolona].replace(slicne_varijacije, glavna_vrednost)

    def prikaz_klastera(self):
        for kolona, klasteri in self.recnik_klastera.items():
            print(f"\nKolona: {kolona}")
            for klaster in klasteri:
                print(f"  Glavna vrednost: {klaster['glavna_vrednost']}")
                print(f"  Slične varijacije: {klaster['slicne_varijacije']}")
            if kolona in self.recnik_ostalih:
                print(f"  Ostale vrednosti: {self.recnik_ostalih[kolona]}")

    def priprema_za_popravku(self, glavne_vrednosti: dict):
        for kolona, vrednosti in glavne_vrednosti.items():
            if kolona not in self.recnik_klastera:
                raise ValueError(f"Kolona '{kolona}' nije pronađena u klasterima.")
            for klaster in self.recnik_klastera[kolona]:
                if klaster["glavna_vrednost"] in vrednosti:
                    klaster["glavna_vrednost"] = vrednosti[klaster["glavna_vrednost"]]
        self.pripremljni_za_popravku = True


    def formatiranje_teksta(self, kolona, regex_input, regex_output):
        if kolona not in self.podaci.columns:
            raise ValueError(f"Kolona '{kolona}' ne postoji u DataFrame-u.")
        self.podaci[kolona] = self.podaci[kolona].astype(str).str.replace(regex_input, regex_output, regex=True)
