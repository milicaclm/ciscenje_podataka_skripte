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
        self.recnik_klastera = {}
        self.recnik_ostalih = {}
        for kolona in kolone:
            if kolona not in self.podaci.columns:
                raise ValueError(f"Kolona '{kolona}' ne postoji u DataFrame-u.")

            
            # Uzimamo sve unikatne ne-prazne vrednosti u originalnom obliku
            originalne_vrednosti = [str(x) for x in self.podaci[kolona].dropna().unique()]
            
            # Mapa iz male-slova varijante (stripovane) ka listi originalnih vrednosti
            # npr. {"beograd": ["Beograd", "beograd", "BEOGRAD "]}
            mapa_norm = {}
            for orig in originalne_vrednosti:
                norm = orig.strip().lower()
                if norm not in mapa_norm:
                    mapa_norm[norm] = []
                mapa_norm[norm].append(orig)

            neobradjeni_norm = set(mapa_norm.keys())
            skupljeni_klasteri = []
            ostale_vrednosti = []

            while neobradjeni_norm:
                sidro_norm = list(neobradjeni_norm)[0]
                
                # Fuzzy poređenje nad mekim/normalizovanim slovima
                slicni_norm = process.extract(sidro_norm, neobradjeni_norm, score_cutoff=prag_slicnosti)
                
                spojene_norm_varijacije = [rezultat[0] for rezultat in slicni_norm]
                
                # Prikupljanje svih originalnih varijacija koje odgovaraju ovim norm vrednostima
                svi_originalni_clanovi = []
                for n_var in spojene_norm_varijacije:
                    svi_originalni_clanovi.extend(mapa_norm[n_var])
                
                # Za glavnu vrednost biramo najučestaliju u podacima ili prvu sa velikim početnim slovom ako postoji
                glavna_vrednost = mapa_norm[sidro_norm][0]
                # Ako u istoj grupi postoji lepo formatirana verzija (npr. Beograd umesto beograd), preferiramo nju
                for orig in svi_originalni_clanovi:
                    if orig.istitle() or orig.isupper():
                        glavna_vrednost = orig
                        break

                if len(svi_originalni_clanovi) > 1:
                    skupljeni_klasteri.append({
                        "glavna_vrednost": glavna_vrednost, 
                        "slicne_varijacije": svi_originalni_clanovi
                    })
                else:
                    ostale_vrednosti.extend(svi_originalni_clanovi)
                
                neobradjeni_norm -= set(spojene_norm_varijacije)
            
            self.recnik_klastera[kolona] = skupljeni_klasteri
            self.recnik_ostalih[kolona] = ostale_vrednosti



    
    def popravi_vrednosti(self):
        for kolona, klasteri in self.recnik_klastera.items():
            for klaster in klasteri:
                glavna_vrednost = klaster["glavna_vrednost"]
                slicne_varijacije = klaster["slicne_varijacije"]
                self.podaci[kolona] = self.podaci[kolona].replace(slicne_varijacije, glavna_vrednost)

    def dodaj_ostalu_u_klaster(self, kolona, ostala_vrednost, glavna_vrednost_klastera):
        if kolona not in self.recnik_klastera:
            return False

        # Pronađi klaster sa odgovarajućom glavnom vrednošću
        target_klaster = None
        for klaster in self.recnik_klastera[kolona]:
            if klaster["glavna_vrednost"] == glavna_vrednost_klastera:
                target_klaster = klaster
                break

        if target_klaster is not None:
            if ostala_vrednost not in target_klaster["slicne_varijacije"]:
                target_klaster["slicne_varijacije"].append(ostala_vrednost)
            if kolona in self.recnik_ostalih and ostala_vrednost in self.recnik_ostalih[kolona]:
                self.recnik_ostalih[kolona].remove(ostala_vrednost)
            return True
        return False

    def dodaj_novi_klaster_iz_ostale(self, kolona, ostala_vrednost, nova_glavna_vrednost=None):
        if kolona not in self.recnik_klastera:
            self.recnik_klastera[kolona] = []

        glavna = nova_glavna_vrednost if nova_glavna_vrednost else ostala_vrednost
        novi_klaster = {
            "glavna_vrednost": glavna,
            "slicne_varijacije": [ostala_vrednost]
        }
        self.recnik_klastera[kolona].append(novi_klaster)
        if kolona in self.recnik_ostalih and ostala_vrednost in self.recnik_ostalih[kolona]:
            self.recnik_ostalih[kolona].remove(ostala_vrednost)
        return True

    def spoji_klastere(self, kolona, glavna1, glavna2, nova_glavna=None):
        if kolona not in self.recnik_klastera:
            return False, "Kolona ne postoji u rečniku klastera."

        klaster1 = None
        klaster2 = None

        for k in self.recnik_klastera[kolona]:
            if k["glavna_vrednost"] == glavna1:
                klaster1 = k
            elif k["glavna_vrednost"] == glavna2:
                klaster2 = k

        if not klaster1 or not klaster2:
            return False, "Jedan ili oba klastera nisu pronađeni."

        zajednicka_glavna = nova_glavna if nova_glavna else glavna1
        nove_varijacije = list(set(klaster1["slicne_varijacije"] + klaster2["slicne_varijacije"]))

        klaster1["glavna_vrednost"] = zajednicka_glavna
        klaster1["slicne_varijacije"] = nove_varijacije

        self.recnik_klastera[kolona].remove(klaster2)
        return True, f"Uspešno spojeni klasteri '{glavna1}' i '{glavna2}' u '{zajednicka_glavna}'."


    def prikaz_klastera(self):
        for kolona, klasteri in self.recnik_klastera.items():
            print(f"\nKolona: {kolona}")
            serija_kolone = self.podaci[kolona].astype(str) if kolona in self.podaci.columns else None
            for klaster in klasteri:
                glavna_vrednost = klaster["glavna_vrednost"]
                varijacije = klaster["slicne_varijacije"]
                
                # Prebrojavanje redova iz originalne tabele koji se ujedučavaju ovim klasterom
                broj_elemenata = serija_kolone.isin(varijacije).sum() if serija_kolone is not None else 0
                
                print(f"  Glavna vrednost: '{glavna_vrednost}' (Ukupno redova u tabeli: {broj_elemenata})")
                print(f"  Slične varijacije: {varijacije}")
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


    def test_primena_formule(self, nova_kolona, izraz_formule, broj_redova=5):
        rezultat = eval(izraz_formule, {"df": self.podaci, "pd": pd})
        if isinstance(rezultat, pd.Series):
            return rezultat.head(broj_redova).to_list()
        else:
            return [rezultat] * min(broj_redova, len(self.podaci))

    def primena_formule(self, nova_kolona, izraz_formule):
        """
        Primer: nova_kolona = 'Ukupno', izraz_formule = "df['Kolicina'] * df['Cena']"
        """
        try:
            # Bezbednija eval konverzija sa df kao lokalnim imenom
            self.podaci[nova_kolona] = eval(izraz_formule, {"df": self.podaci, "pd": pd})
            print(f"Uspešno kreirana/izračunata kolona '{nova_kolona}'.")
            return True
        except Exception as e:
            print(f"Greška pri izvršavanju formule '{izraz_formule}': {e}")
            return False


    def standardizacija_razlicitih_datuma(self, kolona, format_datuma="%Y-%m-%d"):
        """
        Standardizuje datume u zadatoj koloni na određeni format.
        Primer: format_datuma = "%d.%m.%Y" za format "31.12.2023"
        """
        if kolona not in self.podaci.columns:
            raise ValueError(f"Kolona '{kolona}' ne postoji u DataFrame-u.")
        
        try:
            self.podaci[kolona] = pd.to_datetime(self.podaci[kolona], errors='coerce').dt.strftime(format_datuma)
            print(f"Kolona '{kolona}' je standardizovana na format '{format_datuma}'.")
            return True
        except Exception as e:
            print(f"Greška pri standardizaciji datuma u koloni '{kolona}': {e}")
            return False


