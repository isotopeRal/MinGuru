"""Baut die App neu: liest die Transkription, erzeugt Daten und CSV und schreibt ../index.html.

Aufruf aus dem Repository-Wurzelverzeichnis:  python3 quellen/build.py
"""
import os, runpy, shutil

hier = os.path.dirname(os.path.abspath(__file__))
os.chdir(hier)                      # parse.py arbeitet mit Pfaden relativ zu diesem Ordner
runpy.run_path("parse.py")          # erzeugt data.json und die CSV im Ordner quellen/

with open("template.html", encoding="utf-8") as f:
    vorlage = f.read()
with open("data.json", encoding="utf-8") as f:
    daten = f.read()

# Daten in die Seite einsetzen; "</" maskieren, damit kein "</script>" im JSON das Skript beendet
seite = vorlage.replace("__DATA__", daten.replace("</", "<\\/"))

# Fotos der Mohs-Minerale (bilder/mohs/NN.jpg) als data:-URIs einbetten, damit die App eine einzige Datei bleibt.
# Herkunft und Lizenz stehen in bilder/mohs/quellen.json; alle Fotos: Rob Lavinsky, iRocks.com, CC BY-SA 3.0 (Wikimedia Commons).
import base64, json
with open(os.path.join("bilder", "mohs", "quellen.json"), encoding="utf-8") as f:
    mohs = json.load(f)
for nr, q in mohs.items():
    pfad = os.path.join("bilder", "mohs", nr + ".jpg")
    if os.path.exists(pfad):
        with open(pfad, "rb") as f:
            q["src"] = "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()
seite = seite.replace("__MOHS__", json.dumps(mohs, ensure_ascii=False))
with open(os.path.join("..", "index.html"), "w", encoding="utf-8") as f:
    f.write(seite)

shutil.move("Mineralbestimmungstabellen_TU_Berlin.csv",
            os.path.join("..", "daten", "Mineralbestimmungstabellen_TU_Berlin.csv"))
os.remove("data.json")
print("index.html und daten/ aktualisiert.")
