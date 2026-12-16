"""Kurzauswertung der Thermik-Läufe: Bauteiltemperaturen und Randwärmeströme aus runs/<tag>/results.json."""
import json, sys
from pathlib import Path

RUNS = Path(__file__).parent / "runs"


def lade(tag):
    r = json.loads((RUNS / tag / "results.json").read_text())
    return r


def zeile(tag):
    r = lade(tag)
    t = r["results"]["T_by_part"]
    f = r["results"]["surface_flux_W"]
    return dict(tag=tag, valid=r["valid"], knoten=r["mesh"].get("n_nodes"),
                **{f"{k}_{s}": round(v[f"{s}_C"], 2) for k, v in t.items() for s in ("mean", "max", "min")},
                T_top_max=round(r["results"]["T_top_max_C"], 2), fluss=f)


if __name__ == "__main__":
    for tag in sys.argv[1:]:
        z = zeile(tag)
        print(tag, z["valid"], z["knoten"], "Modul max", z["Modul_max"], "| Akku", z["Akku_min"], z["Akku_mean"], z["Akku_max"],
              "| PCB max", z["PCB_max"], "| Luft mean", z["LuftWanne_mean"])
