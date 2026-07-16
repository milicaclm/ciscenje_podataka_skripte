from cistac import CiscenjePodataka
from podaci import Podaci
from popravka import Popravka



if __name__ == "__main__":
    putanja = input("Unesite putanju do fajla (CSV, JSON, Excel): ")
    delim = input("Unesite delimiter (ostavite prazno za podrazumevani): ")
    delim = delim if delim else None
    try:
        podaci_klasa = Podaci(putanja, delim)
        print("Fajl uspešno učitan.")
    except Exception as e:
        print(f"Greška prilikom učitavanja fajla: {e}")
        exit(1)

    cistac_klasa = CiscenjePodataka(podaci_klasa.df)
    popravka_klasa = Popravka(podaci_klasa.df)

