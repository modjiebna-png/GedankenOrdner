# Gedankenordner – Content-Automatisierung (Schritt 1: Bild-Batch-Generierung)

Dieses Skript automatisiert den zeitaufwendigsten Teil deines Workflows:
pro Szene mehrere Bildvarianten bei Leonardo AI generieren, mit konsistentem
Charakter/Stil, und automatisch in eine saubere Ordnerstruktur herunterladen.

Bild-zu-Video (Grok) ist absichtlich noch NICHT enthalten – das kommt als
optionaler zweiter Schritt, sobald Schritt 1 zuverlässig läuft.

## Was das Skript tut

1. Liest deine Szenenliste aus einer Textdatei (eine Szene pro Zeile).
2. Baut pro Szene einen vollständigen Prompt: festes Charakter-/Stil-Template
   (`config.py`) + deine individuelle Szenenbeschreibung.
3. Fragt bei Leonardo AI mehrere Bildvarianten auf einmal an (`num_images`),
   mit fixem Seed und Stil für mehr Konsistenz zwischen den Szenen.
4. Wartet, bis die Bilder fertig sind, und lädt sie automatisch herunter.
5. Legt alles ordentlich benannt ab: `output/<video-name>/scene_01/...jpg` usw.

## Einmalige Einrichtung

Du brauchst Python 3.10 oder neuer. Führe diese Befehle im Ordner
`content-automation/` aus:

```bash
# 1. Virtuelle Umgebung anlegen (isoliert die Pakete von deinem restlichen System)
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 2. Benötigte Pakete installieren
pip install -r requirements.txt

# 3. .env-Datei aus der Vorlage erstellen und deinen echten API Key eintragen
cp .env.example .env
# Dann .env in einem Texteditor öffnen und LEONARDO_API_KEY=... eintragen.
# WICHTIG: Diese Datei wird nie committed (steht in .gitignore).
```

Deinen Leonardo API Key findest du in deinem Leonardo-AI-Account unter
API Access / API Keys.

## Charakter-/Stil-Template

`CHARACTER_STYLE_TEMPLATE` in `config.py` beschreibt deinen bestehenden
Charakter (kahler Kopf, Sonnenbrille, hellblaues Hemd, einfacher flacher
Zeichenstil vor detailliertem, semi-realistischem Hintergrund) in Textform.
Diese Beschreibung wird vor jede Szene gehängt.

Zusätzlich nutzt das Skript Leonardos **Character Reference**-Funktion: Ein
echtes Bild deines Charakters (`character_reference/reference.jpg`, liegt
schon im Projekt) wird vor jeder Generierung hochgeladen und als
Bild-Referenz mitgeschickt (`USE_CHARACTER_REFERENCE = True` in
`config.py`). Das kombiniert Text-Beschreibung + echtes Referenzbild und
sollte die Konsistenz deutlich verbessern.

Wenn du ein anderes/neueres Referenzbild nutzen willst: einfach die Datei
`character_reference/reference.jpg` ersetzen (gleicher Dateiname), oder
`CHARACTER_REFERENCE_IMAGE_PATH` in `config.py` auf einen anderen Pfad
setzen. Über `CHARACTER_REFERENCE_STRENGTH` (`Low` / `Mid` / `High`)
steuerst du, wie stark sich die Generierung am Referenzbild orientiert –
höher = treuer zum Referenzbild, aber ggf. weniger Variation in der Pose.

Prüfe außerdem `LEONARDO_MODEL_ID` und `PRESET_STYLE` – die aktuelle Liste
der Modelle findest du in der Leonardo-Doku ("List of Models"). Der Wert in
`config.py` ist ein Platzhalter und sollte einmal gegen ein Modell deiner
Wahl ausgetauscht werden.

## Benutzung

Lege eine Textdatei mit deinen Szenen an (siehe `scenes.example.txt` als
Vorlage), z.B. `mein-video-scenes.txt`:

```
Der Charakter sitzt nachdenklich am Schreibtisch
Der Charakter geht durch einen Nebel aus Gedanken-Sprechblasen
...
```

Dann starten:

```bash
python -m src.generate --scenes mein-video-scenes.txt --video-name video-001
```

Ergebnis:

```
output/
  video-001/
    scene_01/
      video-001_scene_01_variant_01.jpg
      video-001_scene_01_variant_02.jpg
      ...
    scene_02/
      ...
```

Diese Ordnerstruktur kannst du direkt in CapCut importieren.

## Kosten im Blick behalten

Jeder Aufruf verbraucht Leonardo-Credits proportional zu
`NUM_IMAGES_PER_SCENE` (Standard: 4) mal Anzahl Szenen. Passe den Wert in
`config.py` an, wenn du zunächst mit weniger Varianten testen willst.

## Nächste Schritte (noch nicht umgesetzt)

- **Bild-zu-Video (optional, Schritt 2):** Sobald die Bild-Konsistenz passt,
  kann `src/leonardo_client.py` um den Endpoint
  `POST /generations-motion-svd` erweitert werden, um aus dem ausgewählten
  Bild pro Szene automatisch einen Clip zu erzeugen.
- **Auswahl der besten Variante:** Aktuell lädst du alle Varianten herunter
  und wählst manuell die beste pro Szene aus, bevor es nach CapCut geht.
