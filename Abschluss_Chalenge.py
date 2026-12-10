import json
import time
from dataclasses import dataclass
from functools import wraps


# 1) Der Typ Transaktion
@dataclass
class Transaktion:
    konto: str
    betrag: float
    kategorie: str


# 2) Der Generator: liest Zeile für Zeile, nie die ganze Datei
def lese_transaktionen(pfad, statistik):
    with open(pfad) as datei:
        for zeile in datei:  # die Datei liefert ihre Zeilen lazy
            try:
                d = json.loads(zeile)
                yield Transaktion(
                    konto=d["konto"],
                    betrag=float(d["betrag"]),
                    kategorie=d["kategorie"],
                )
            except (ValueError, KeyError, TypeError):
                # ValueError: kein gültiges JSON (JSONDecodeError) oder Betrag keine Zahl
                # KeyError:   Pflichtfeld fehlt
                # TypeError:  gültiges JSON, aber kein Objekt (z. B. nur "5" oder eine Liste)
                statistik["fehler"] += 1


# 3) Der Dekorator: misst die Laufzeit und trägt sie in den Bericht ein
def zeit_messen(funktion):
    @wraps(funktion)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        bericht = funktion(*args, **kwargs)
        bericht["dauer_sekunden"] = round(time.perf_counter() - start, 4)
        return bericht
    return wrapper


# 4) Die Auswertung: EIN Durchlauf, vier Ergebnisse
@zeit_messen
def auswerten(pfad):
    statistik = {"fehler": 0}
    summen = {}
    konten = set()
    top3 = []  # höchstens 3 Einträge, absteigend nach Betrag sortiert

    for t in lese_transaktionen(pfad, statistik):
        summen[t.kategorie] = summen.get(t.kategorie, 0.0) + t.betrag
        konten.add(t.konto)
        top3.append(t)
        top3.sort(key=lambda eintrag: eintrag.betrag, reverse=True)
        top3 = top3[:3]
    return {
        "summe_je_kategorie": {k: round(summen[k], 2) for k in sorted(summen)},
        "konten": sorted(konten),
        "groesste": [
            {"konto": t.konto, "betrag": t.betrag, "kategorie": t.kategorie}
            for t in top3
        ],
        "fehlerhafte_zeilen": statistik["fehler"],
    }


if __name__ == "__main__":
    bericht = auswerten("transaktionen.jsonl")
    with open("bericht.json", "w", encoding="utf-8") as datei:
        json.dump(bericht, datei, indent=2, ensure_ascii=False)
    print("bericht.json geschrieben")