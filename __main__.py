from cistac import CiscenjePodataka
from podaci import Podaci
from popravka import Popravka
from statistika import Statistika
import questionary
import matplotlib.pyplot as plt


def meni_ciscenje(podaci_obj: Podaci):
    cistac = CiscenjePodataka(podaci_obj.df)
    while True:
        akcija = questionary.select(
            "MENI - ČIŠĆENJE PODATAKA:",
            choices=[
                "1. Konfiguriši i pokreni čišćenje",
                "2. Prikazi trenutne podatke (prvih 5 redova)",
                "3. Nazad na glavni meni"
            ]
        ).ask()

        if akcija is None or akcija.startswith("3."):
            break
        elif akcija.startswith("2."):
            print("\nTrenutni podaci:")
            podaci_obj.prikaz()
            print()
        elif akcija.startswith("1."):
            opcije = questionary.checkbox(
                "Izaberite opcije za čišćenje (Razmaknica za označavanje, Enter za potvrdu):",
                choices=[
                    questionary.Choice("Ukloni duplikate", checked=False),
                    questionary.Choice("Ukloni nedostajuće vrednosti", checked=False),
                    questionary.Choice("Ukloni samo potpuno prazne redove", checked=False),
                    questionary.Choice("Trimuj polja (ukloni vodeće/prateće razmake)", checked=False)
                ]
            ).ask()

            if opcije is not None:
                duplikati = "Ukloni duplikate" in opcije
                nedostajuce = "Ukloni nedostajuće vrednosti" in opcije
                samo_prazne = "Ukloni samo potpuno prazne redove" in opcije
                trim_polja = "Trimuj polja (ukloni vodeće/prateće razmake)" in opcije

                print("\nPokretanje čišćenja...")
                podaci_obj.df = cistac.ciscenje(
                    duplikati=duplikati,
                    nedostajuce=nedostajuce,
                    samo_prazne=samo_prazne,
                    trim_polja=trim_polja
                )
                podaci_obj.sacuvaj_undo()
                print("Čišćenje uspešno izvršeno!\n")



def meni_popravka(podaci_obj: Podaci):
    popravka = Popravka(podaci_obj.df)
    while True:
        akcija = questionary.select(
            "MENI - POPRAVKA PODATAKA:",
            choices=[
                "1. Napravi klastere sličnih vrednosti (Izbor kolona)",
                "2. Rasporedi ostale vrednosti u postojeće klastere",
                "3. Napravi novi klaster od neraspoređene (ostale) vrednosti",
                "4. Spoji dva postojeća klastera",
                "5. Izaberi/izmeni reperezentativnu vrednost za svaki klaster",
                "6. Primeni popravku klastera na podatke",
                "7. Izračunavanje nove kolone pomoću formule",
                "8. Prikazi trenutne klastere",
                "9. Prikazi trenutne podatke",
                "10. Nazad na glavni meni"
            ]
        ).ask()

        if akcija is None or akcija.startswith("10."):
            break
        elif akcija.startswith("9."):
            print("\nTrenutni podaci:")
            podaci_obj.prikaz()
            print()
        elif akcija.startswith("8."):
            print("\nTrenutni klasteri:")
            popravka.prikaz_klastera()
            print()


        elif akcija.startswith("1."):
            sve_kolone = list(podaci_obj.df.columns)
            if not sve_kolone:
                print("Nema dostupnih kolona u tabeli.")
                continue

            izabrane_kolone = questionary.checkbox(
                "Izaberite kolone nad kojima želite da napravite klastere (Razmaknica za označavanje, Enter za potvrdu):",
                choices=[questionary.Choice(c, checked=False) for c in sve_kolone]
            ).ask()

            if izabrane_kolone:
                prag_input = questionary.text("Unesite prag sličnosti (0-100, podrazumevano 75):").ask()
                try:
                    prag = float(prag_input) if prag_input else 75
                except ValueError:
                    prag = 75

                print("\nPravljenje klastera...")
                popravka.napravi_klastere(*izabrane_kolone, prag_slicnosti=prag)
                print("Klasteri uspešno kreirani! Možete ih pregledati ili primeniti popravku.\n")
        elif akcija.startswith("2."):
            if not popravka.recnik_klastera:
                print("Prvo morate napraviti klastere (opcija 1).")
                continue

            ima_ostalih = any(len(v) > 0 for v in popravka.recnik_ostalih.values())
            if not ima_ostalih:
                print("Nema ostalih (unikatnih) vrednosti za raspoređivanje u klastere.\n")
                continue

            for kolona, ostale in list(popravka.recnik_ostalih.items()):
                if not ostale:
                    continue

                klasteri = popravka.recnik_klastera.get(kolona, [])
                if not klasteri:
                    print(f"Za kolonu '{kolona}' nema kreiranih klastera.")
                    continue

                list_ostale = list(ostale)
                istorija_akcija = []  # Pamti izmene za Undo
                idx = 0

                print(f"\n--- Sređivanje ostalih vrednosti za kolonu: '{kolona}' ---")
                while idx < len(list_ostale):
                    ostala = list_ostale[idx]
                    trenutni_klasteri = [k["glavna_vrednost"] for k in popravka.recnik_klastera.get(kolona, [])]
                    
                    choices = trenutni_klasteri + ["+ Napravi novi klaster od ove vrednosti", " Preskoči ovu vrednost"]
                    if idx > 0:
                        choices.append("↩ Nazad (Undo prethodni korak)")

                    izbor = questionary.select(
                        f"[{idx+1}/{len(list_ostale)}] Dodeli ostalu vrednost '{ostala}' klasteru (Enter za potvrdu):",
                        choices=choices
                    ).ask()

                    if izbor is None:
                        break

                    if izbor == "↩ Nazad (Undo prethodni korak)":
                        idx -= 1
                        poslednja = istorija_akcija.pop()
                        # Vraćanje stanja
                        if poslednja["tip"] == "dodaj":
                            # Vrati u ostale
                            if poslednja["ostala"] not in popravka.recnik_ostalih[kolona]:
                                popravka.recnik_ostalih[kolona].append(poslednja["ostala"])
                            # Ukloni iz klastera
                            for k in popravka.recnik_klastera[kolona]:
                                if k["glavna_vrednost"] == poslednja["klaster"] and poslednja["ostala"] in k["slicne_varijacije"]:
                                    k["slicne_varijacije"].remove(poslednja["ostala"])
                        elif poslednja["tip"] == "novi":
                            # Ukloni kreirani klaster
                            popravka.recnik_klastera[kolona] = [k for k in popravka.recnik_klastera[kolona] if k["glavna_vrednost"] != poslednja["glavna"]]
                            if poslednja["ostala"] not in popravka.recnik_ostalih[kolona]:
                                popravka.recnik_ostalih[kolona].append(poslednja["ostala"])
                        print(f"↩ Vraćeno unazad na prethodni korak za '{list_ostale[idx]}'.")
                        continue

                    elif izbor == " Preskoči ovu vrednost":
                        istorija_akcija.append({"tip": "preskoci", "ostala": ostala})
                        idx += 1

                    elif izbor == "+ Napravi novi klaster od ove vrednosti":
                        naziv_izbor = questionary.select(
                            f"Izaberite naziv reprezentativne vrednosti za novi klaster sa vrednošću '{ostala}':",
                            choices=[f"Isti naziv ('{ostala}')", " Unesi novi naziv ručno"]
                        ).ask()

                        if naziv_izbor == " Unesi novi naziv ručno":
                            novi_naziv = questionary.text("Unesite novi naziv reprezentativne vrednosti:").ask()
                            glavna_v = novi_naziv if novi_naziv else ostala
                        else:
                            glavna_v = ostala

                        popravka.dodaj_novi_klaster_iz_ostale(kolona, ostala, glavna_v)
                        istorija_akcija.append({"tip": "novi", "ostala": ostala, "glavna": glavna_v})
                        print(f"Uspešno kreiran novi klaster '{glavna_v}' sa vrednošću '{ostala}'.")
                        idx += 1

                    else:
                        popravka.dodaj_ostalu_u_klaster(kolona, ostala, izbor)
                        istorija_akcija.append({"tip": "dodaj", "ostala": ostala, "klaster": izbor})
                        print(f"Vrednost '{ostala}' uspešno dodata u klaster sa glavnom vrednošću '{izbor}'.")
                        idx += 1

                # Na samom kraju prolaza
                if idx >= len(list_ostale) and len(list_ostale) > 0:
                    while True:
                        krajnji_potvrda = questionary.select(
                            "\nZavršeni svi elementi u koloni. Šta želite da uradite?",
                            choices=[" Potvrdi sve izmene za ovu kolonu", "↩ Undo (Vrati se na poslednju vrednost)"]
                        ).ask()

                        if krajnji_potvrda == "↩ Undo (Vrati se na poslednju vrednost)":
                            idx -= 1
                            poslednja = istorija_akcija.pop()
                            if poslednja["tip"] == "dodaj":
                                if poslednja["ostala"] not in popravka.recnik_ostalih[kolona]:
                                    popravka.recnik_ostalih[kolona].append(poslednja["ostala"])
                                for k in popravka.recnik_klastera[kolona]:
                                    if k["glavna_vrednost"] == poslednja["klaster"] and poslednja["ostala"] in k["slicne_varijacije"]:
                                        k["slicne_varijacije"].remove(poslednja["ostala"])
                            elif poslednja["tip"] == "novi":
                                popravka.recnik_klastera[kolona] = [k for k in popravka.recnik_klastera[kolona] if k["glavna_vrednost"] != poslednja["glavna"]]
                                if poslednja["ostala"] not in popravka.recnik_ostalih[kolona]:
                                    popravka.recnik_ostalih[kolona].append(poslednja["ostala"])
                            print(f"↩ Vraćeno na poslednju vrednost '{list_ostale[idx]}'.")
                            
                            # Nastavak unutrašnje petlje
                            while idx < len(list_ostale):
                                ostala = list_ostale[idx]
                                trenutni_klasteri = [k["glavna_vrednost"] for k in popravka.recnik_klastera.get(kolona, [])]
                                choices = trenutni_klasteri + ["+ Napravi novi klaster od ove vrednosti", " Preskoči ovu vrednost"]
                                if idx > 0:
                                    choices.append("↩ Nazad (Undo prethodni korak)")

                                izbor = questionary.select(
                                    f"[{idx+1}/{len(list_ostale)}] Dodeli ostalu vrednost '{ostala}' klasteru (Enter za potvrdu):",
                                    choices=choices
                                ).ask()

                                if izbor is None:
                                    break
                                if izbor == "↩ Nazad (Undo prethodni korak)":
                                    idx -= 1
                                    poslednja = istorija_akcija.pop()
                                    if poslednja["tip"] == "dodaj":
                                        if poslednja["ostala"] not in popravka.recnik_ostalih[kolona]:
                                            popravka.recnik_ostalih[kolona].append(poslednja["ostala"])
                                        for k in popravka.recnik_klastera[kolona]:
                                            if k["glavna_vrednost"] == poslednja["klaster"] and poslednja["ostala"] in k["slicne_varijacije"]:
                                                k["slicne_varijacije"].remove(poslednja["ostala"])
                                    elif poslednja["tip"] == "novi":
                                        popravka.recnik_klastera[kolona] = [k for k in popravka.recnik_klastera[kolona] if k["glavna_vrednost"] != poslednja["glavna"]]
                                        if poslednja["ostala"] not in popravka.recnik_ostalih[kolona]:
                                            popravka.recnik_ostalih[kolona].append(poslednja["ostala"])
                                    continue
                                elif izbor == " Preskoči ovu vrednost":
                                    istorija_akcija.append({"tip": "preskoci", "ostala": ostala})
                                    idx += 1
                                elif izbor == "+ Napravi novi klaster od ove vrednosti":
                                    naziv_izbor = questionary.select(
                                        f"Izaberite naziv reprezentativne vrednosti za novi klaster sa vrednošću '{ostala}':",
                                        choices=[f"Isti naziv ('{ostala}')", " Unesi novi naziv ručno"]
                                    ).ask()
                                    glavna_v = questionary.text("Unesite novi naziv:").ask() if naziv_izbor == " Unesi novi naziv ručno" else ostala
                                    glavna_v = glavna_v if glavna_v else ostala
                                    popravka.dodaj_novi_klaster_iz_ostale(kolona, ostala, glavna_v)
                                    istorija_akcija.append({"tip": "novi", "ostala": ostala, "glavna": glavna_v})
                                    idx += 1
                                else:
                                    popravka.dodaj_ostalu_u_klaster(kolona, ostala, izbor)
                                    istorija_akcija.append({"tip": "dodaj", "ostala": ostala, "klaster": izbor})
                                    idx += 1
                        else:
                            print("Sređivanje za kolonu potvrdjeno!")
                            break

            print("\nSređivanje ostalih vrednosti završeno!\n")

        elif akcija.startswith("3."):
            ima_ostalih = any(len(v) > 0 for v in popravka.recnik_ostalih.values())
            if not ima_ostalih:
                print("Nema neraspoređenih (ostalih) vrednosti.\n")
                continue

            for kolona, ostale in list(popravka.recnik_ostalih.items()):
                if not ostale:
                    continue

                print(f"\n--- Pravljenje novog klastera za neraspoređene vrednosti u koloni '{kolona}' ---")
                izabrane_ostale = questionary.checkbox(
                    f"Izaberite ostale vrednosti u koloni '{kolona}' od kojih pravite NOVI klaster:",
                    choices=[questionary.Choice(o, checked=False) for o in ostale]
                ).ask()

                if izabrane_ostale:
                    glavna = questionary.select(
                        "Izaberite koja će biti glavna (reprezentativna) vrednost novog klastera:",
                        choices=izabrane_ostale + [" Unesi novu vrednost ručno"]
                    ).ask()

                    if glavna == " Unesi novu vrednost ručno":
                        glavna = questionary.text("Unesite naziv nove reprezentativne vrednosti:").ask()

                    if glavna:
                        popravka.dodaj_novi_klaster_iz_ostale(kolona, izabrane_ostale[0], glavna)
                        for ostala in izabrane_ostale[1:]:
                            popravka.dodaj_ostalu_u_klaster(kolona, ostala, glavna)
                        print(f"Novi klaster '{glavna}' uspešno kreiran sa članovima: {izabrane_ostale}\n")

        elif akcija.startswith("4."):
            if not popravka.recnik_klastera:
                print("Nema kreiranih klastera za spajanje.\n")
                continue

            kolone_sa_klasterima = [k for k, v in popravka.recnik_klastera.items() if len(v) >= 2]
            if not kolone_sa_klasterima:
                print("Nijedna kolona nema više od jednog klastera za spajanje.\n")
                continue

            izabrana_kolona = questionary.select(
                "Izaberite kolonu u kojoj želite da spojite dva klastera:",
                choices=kolone_sa_klasterima + [" Odustani"]
            ).ask()

            if izabrana_kolona and izabrana_kolona != " Odustani":
                lista_klastera = popravka.recnik_klastera[izabrana_kolona]
                opcije_klastera = [f"{k['glavna_vrednost']} (varijacije: {k['slicne_varijacije']})" for k in lista_klastera]

                k1_izbor = questionary.select(
                    "Izaberite PRVI klaster za spajanje:",
                    choices=opcije_klastera + [" Odustani"]
                ).ask()

                if k1_izbor and k1_izbor != " Odustani":
                    k1_idx = opcije_klastera.index(k1_izbor)
                    glavna1 = lista_klastera[k1_idx]["glavna_vrednost"]

                    preostale_opcije = [op for op in opcije_klastera if op != k1_izbor]
                    k2_izbor = questionary.select(
                        "Izaberite DRUGI klaster za spajanje:",
                        choices=preostale_opcije + [" Odustani"]
                    ).ask()

                    if k2_izbor and k2_izbor != " Odustani":
                        k2_idx = opcije_klastera.index(k2_izbor)
                        glavna2 = lista_klastera[k2_idx]["glavna_vrednost"]

                        nova_glavna_izbor = questionary.select(
                            "Izaberite koja vrednost će biti reprezentativna za spojeni klaster:",
                            choices=[glavna1, glavna2, " Unesi novu vrednost ručno"]
                        ).ask()

                        if nova_glavna_izbor == " Unesi novu vrednost ručno":
                            nova_glavna = questionary.text("Unesite novu reprezentativnu vrednost:").ask()
                        else:
                            nova_glavna = nova_glavna_izbor

                        if nova_glavna:
                            uspeh, poruka = popravka.spoji_klastere(izabrana_kolona, glavna1, glavna2, nova_glavna)
                            print(f"\n{poruka}\n")

        elif akcija.startswith("5."):
            if not popravka.recnik_klastera:
                print("Nema kreiranih klastera za podešavanje.\n")
                continue

            print("\n--- Podešavanje reprezentativnih vrednosti po klasterima ---")
            for kolona, klasteri in popravka.recnik_klastera.items():
                if not klasteri:
                    continue
                print(f"\nKolona: {kolona}")
                idx = 0
                stari_glavne = [k["glavna_vrednost"] for k in klasteri]
                
                while idx < len(klasteri):
                    klaster = klasteri[idx]
                    varijacije = klaster["slicne_varijacije"]
                    trenutna_glavna = klaster["glavna_vrednost"]

                    choices = varijacije + [" Zadrži trenutnu", " Unesi novu vrednost ručno"]
                    if idx > 0:
                        choices.append("↩ Nazad (Undo prethodni korak)")

                    izbor_glavne = questionary.select(
                        f"[{idx+1}/{len(klasteri)}] Izaberite novu reprezentativnu vrednost za klaster {varijacije} (Trenutno: '{trenutna_glavna}'):",
                        choices=choices
                    ).ask()

                    if izbor_glavne is None:
                        break

                    if izbor_glavne == "↩ Nazad (Undo prethodni korak)":
                        idx -= 1
                        klasteri[idx]["glavna_vrednost"] = stari_glavne[idx]
                        print(f"↩ Vraćeno na prethodni klaster '{stari_glavne[idx]}'.")
                        continue

                    if izbor_glavne == " Unesi novu vrednost ručno":
                        nova_custom = questionary.text("Unesite željenu novu reprezentativnu vrednost:").ask()
                        if nova_custom:
                            klaster["glavna_vrednost"] = nova_custom
                            print(f"Nova reprezentativna vrednost postavljena na: '{nova_custom}'")
                    elif izbor_glavne and izbor_glavne != " Zadrži trenutnu":
                        klaster["glavna_vrednost"] = izbor_glavne
                        print(f"Nova reprezentativna vrednost postavljena na: '{izbor_glavne}'")

                    idx += 1

                if idx >= len(klasteri) and len(klasteri) > 0:
                    questionary.select(
                        "\nPodešavanje reprezentativnih vrednosti završeno! Potvrdite izmene:",
                        choices=[" Potvrdi sve izmene"]
                    ).ask()

            print("\nPodešavanje reprezentativnih vrednosti završeno!\n")

        elif akcija.startswith("6."):
            if not popravka.recnik_klastera:
                print("Prvo morate napraviti klastere (opcija 1).")
            else:
                dostupne_kolone_klasteri = list(popravka.recnik_klastera.keys())
                izabrane_za_popravku = questionary.checkbox(
                    "Izaberite kolone nad kojima želite da primenite popravku (Razmaknica za označavanje, Enter za potvrdu):",
                    choices=[questionary.Choice(c, checked=True) for c in dostupne_kolone_klasteri]
                ).ask()

                if izabrane_za_popravku:
                    for kolona in izabrane_za_popravku:
                        klasteri = popravka.recnik_klastera[kolona]
                        for klaster in klasteri:
                            glavna = klaster["glavna_vrednost"]
                            varijacije = klaster["slicne_varijacije"]
                            podaci_obj.df[kolona] = podaci_obj.df[kolona].replace(varijacije, glavna)
                    podaci_obj.sacuvaj_undo()
                    print(f"Popravka uspešno primenjena za kolone: {', '.join(izabrane_za_popravku)}\n")



        elif akcija.startswith("7."):
            nova_kolona = questionary.text("Unesite ime nove (ili postojeće) kolone za rezultat formule:").ask()

            if nova_kolona:
                while True:
                    print("\nPrimeri formula:")
                    print(" - Množenje dve kolone: df['Kolicina'] * df['Cena']")
                    print(" - Sabiranje: df['Cena'] + 100")
                    print(" - Konkatenacija teksta: df['Ime'] + ' ' + df['Prezime']")
                    izraz = questionary.text("Unesite matematičku/tekstualnu formulu sa 'df['NazivKolone']':").ask()

                    if not izraz:
                        print("Izraz za formulu nije unet. Operacija otkazana.\n")
                        break

                    try:
                        primeri_rezultata = popravka.test_primena_formule(nova_kolona, izraz)
                    except Exception as e:
                        print(f"\nGreška pri testiranju formule: {e}")
                        print("Proverite da li su imena kolona tačna i u formatu df['NazivKolone'].\n")
                        continue

                    print(f"\n--- PREGLED REZULTATA FORMULE za novu kolonu '{nova_kolona}' ---")
                    print("Prvih 5 izračunatih vrednosti:")
                    for idx, val in enumerate(primeri_rezultata, 1):
                        print(f"  Red {idx}: {val}")

                    potvrda = questionary.select(
                        "\nŠta želite da uradite sa ovom formulom?",
                        choices=[
                            " Primeni formulu i sačuvaj novu kolonu u podacima",
                            " Izmeni formulu ili ime kolone",
                            " Odustani bez promena"
                        ]
                    ).ask()

                    if potvrda is None or potvrda.startswith(" Odustani"):
                        print("Primena formule otkazana.\n")
                        break
                    elif potvrda.startswith(" Izmeni"):
                        continue
                    elif potvrda.startswith(" Primeni"):
                        popravka.primena_formule(nova_kolona, izraz)
                        podaci_obj.sacuvaj_undo()
                        print(f"Kolona '{nova_kolona}' uspešno izračunata i dodata u podatke!\n")
                        break







def meni_statistika(podaci_obj: Podaci):
    stat = Statistika(podaci_obj.df)
    while True:
        akcija = questionary.select(
            "MENI - STATISTIKA I ANALIZA:",
            choices=[
                "1. Ručno definiši numeričke i kategorijske kolone",
                "2. Izaberi i prikaži analize (Opisna, Korelacija, Distribucija)",
                "3. Ukloni autlajere (skraćivanje na IQR granice)",
                "4. Prikazi trenutne podatke",
                "5. Nazad na glavni meni"
            ]
        ).ask()

        if akcija is None or akcija.startswith("5."):
            break
        elif akcija.startswith("4."):
            print("\nTrenutni podaci:")
            podaci_obj.prikaz()
            print()
        elif akcija.startswith("1."):
            sve_kolone = list(podaci_obj.df.columns)
            izabrane_numericke = questionary.checkbox(
                "Izaberite NUMERIČKE kolone (sve ostale kolone će automatski postati KATEGORIJSKE):",
                choices=[questionary.Choice(c, checked=(c in stat.numeric_columns)) for c in sve_kolone]
            ).ask()

            if izabrane_numericke is not None:
                stat = Statistika(podaci_obj.df, numeric_columns=izabrane_numericke)
                print(f"\nUspešno definisane kolone!")
                print(f" - Numeričke kolone ({len(stat.numeric_columns)}): {stat.numeric_columns}")
                print(f" - Kategorijske kolone ({len(stat.categorical_columns)}): {stat.categorical_columns}\n")

        elif akcija.startswith("2."):
            izabrane_analize = questionary.checkbox(
                "Izaberite statističke prikaze (Razmaknica za označavanje, Enter za potvrdu):",
                choices=[
                    questionary.Choice("Opisna statistika", checked=False),
                    questionary.Choice("Korelaciona matrica", checked=False),
                    questionary.Choice("Distribucija kategorijskih kolona", checked=False)
                ]
            ).ask()


            if izabrane_analize:
                print("\n--- REZULTATI STATISTIKE ---")
                if "Opisna statistika" in izabrane_analize:
                    stat.prikazi_opisnu_statistiku()
                if "Korelaciona matrica" in izabrane_analize:
                    stat.prikazi_korelacionu_matricu()
                if "Distribucija kategorijskih kolona" in izabrane_analize:
                    stat.prikazi_distribuciju_kategorickih()
                print("-----------------------------\n")
        elif akcija.startswith("3."):
            if not stat.numeric_columns:
                print("Nema dostupnih numeričkih kolona za obradu autlajera.\n")
                continue

            akcije_recnik = {"ukloni": [], "označi": [], "ograniči": []}
            
            print("\n--- OBRADA AUTLAJERA (IQR metoda) ---")
            for kolona in stat.numeric_columns:
                izbor_akcije = questionary.select(
                    f"Izaberite akciju za autlajere u koloni '{kolona}':",
                    choices=[
                        " Preskoči ovu kolonu",
                        " Ukloni (briše redove sa autlajerima)",
                        " Označi (dodaje novu True/False kolonu)",
                        " Ograniči (skraćuje vrednosti na IQR granice)"
                    ]
                ).ask()

                if izbor_akcije is None or izbor_akcije.startswith(" Preskoči"):
                    continue
                elif izbor_akcije.startswith(" Ukloni"):
                    akcije_recnik["ukloni"].append(kolona)
                elif izbor_akcije.startswith(" Označi"):
                    akcije_recnik["označi"].append(kolona)
                elif izbor_akcije.startswith(" Ograniči"):
                    akcije_recnik["ograniči"].append(kolona)

            # Ako je bar jedna kolona odabrana za obradu
            if any(len(v) > 0 for v in akcije_recnik.values()):
                stat.IQR_autlajeri(akcije=akcije_recnik)
                podaci_obj.sacuvaj_undo()
                print("Obrada autlajera uspešno završena!\n")
            else:
                print("Nijedna akcija nije izabrana.\n")



def glavni_meni():
    import tkinter as tk
    from tkinter import filedialog

    # Inicijalizacija hidden root prozora za tkinter dijalog
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)

    print("Otvara se prozor za izbor fajla...")
    putanja = filedialog.askopenfilename(
        title="Izaberite fajl sa podacima",
        filetypes=[
            ("Podržani fajlovi", "*.csv *.json *.xlsx *.xls"),
            ("CSV fajlovi", "*.csv"),
            ("JSON fajlovi", "*.json"),
            ("Excel fajlovi", "*.xlsx *.xls"),
            ("Svi fajlovi", "*.*")
        ]
    )
    root.destroy()

    if not putanja:
        print("Nijedan fajl nije izabran. Izlaz iz programa.")
        return

    print(f"Izabran fajl: {putanja}")

    delim = None
    if putanja.endswith(".csv"):
        delim_input = input("Unesite delimiter za CSV (ostavite prazno za podrazumevani ','): ").strip()
        delim = delim_input if delim_input else None

    try:
        podaci_obj = Podaci(putanja, delim)
        print("Fajl uspešno učitan.\n")
    except Exception as e:
        print(f"Greška prilikom učitavanja fajla: {e}")
        return

    while True:
        glavni_izbor = questionary.select(
            "GLAVNI MENI - Izaberite modul:",
            choices=[
                "1. Čišćenje podataka",
                "2. Popravka podataka",
                "3. Statistika i analiza",
                "4. Prikazi trenutne podatke",
                "5. Sačuvaj izmenjene podatke",
                "6. Izlaz"
            ]
        ).ask()

        if glavni_izbor is None or glavni_izbor.startswith("6."):
            print("Izlaz iz programa.")
            break
        elif glavni_izbor.startswith("1."):
            meni_ciscenje(podaci_obj)
        elif glavni_izbor.startswith("2."):
            meni_popravka(podaci_obj)
        elif glavni_izbor.startswith("3."):
            meni_statistika(podaci_obj)
        elif glavni_izbor.startswith("4."):
            print("\nTrenutni podaci (prvih 10 redova):")
            if podaci_obj.df is not None:
                print(podaci_obj.df.head(10))
            else:
                print("Nema podataka za prikaz.")
            print()
        elif glavni_izbor.startswith("5."):
            root = tk.Tk()
            root.withdraw()
            root.attributes('-topmost', True)
            
            putanja_za_cuvanje = filedialog.asksaveasfilename(
                title="Sačuvaj izmenjene podatke kao",
                defaultextension=".csv",
                filetypes=[
                    ("CSV fajl", "*.csv"),
                    ("Excel fajl", "*.xlsx"),
                    ("JSON fajl", "*.json"),
                    ("Svi fajlovi", "*.*")
                ]
            )
            root.destroy()

            if putanja_za_cuvanje:
                nacin_cuvanja = questionary.select(
                    "Izaberite da li želite zaglavlje pri čuvanju (CSV ili Excel):",
                    choices=[
                        " Sa zaglavljem (standardni fajl sa imenima kolona)",
                        " BEZ zaglavlja (samo redovi podataka, spremno za ubacivanje ispod postojeće tabele)"
                    ]
                ).ask()

                bez_zaglavlja = nacin_cuvanja is not None and nacin_cuvanja.startswith(" BEZ")
                podaci_obj.sacuvaj(putanja_za_cuvanje, bez_zaglavlja=bez_zaglavlja)
            else:
                print("Čuvanje otkazano.\n")




if __name__ == "__main__":
    glavni_meni()
