import pandas as pd
from pandas.api.types import infer_dtype
from pydantic import BaseModel, ValidationError, validator
from rapidfuzz import fuzz, process

class Popravka:

    #otkrij i dodeli tipove kolonama
    def __init__(self, podaci: pd.DataFrame):
        self.podaci = podaci
    
    def dodeli_tipove(self):

    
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


    def otkrivanje_stamparskih_gresaka(self):


        

    def formatiranje_teksta(self, br_kolone, regex_input, regex_output):
        pass
