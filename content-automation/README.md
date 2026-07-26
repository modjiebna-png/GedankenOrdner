# Gedankenordner – Content-Automatisierung

Automatisiert die zwei zeitaufwendigsten Teile deines Workflows:

- **Schritt 1:** pro Szene mehrere Bildvarianten bei Leonardo AI generieren,
  mit konsistentem Charakter/Stil, automatisch heruntergeladen.
- **Schritt 2 (optional):** aus der von dir ausgewählten Bildvariante pro
  Szene per Leonardos eigenem **Motion 2.0**-Feature einen kurzen Videoclip
  erzeugen – alles im selben Tool/Abo, kein zusätzlicher Account (z.B. Grok)
  nötig.

Zwischen Schritt 1 und 2 schaust du dir die generierten Bildvarianten an und
wählst bewusst eine pro Szene aus (siehe unten) – so werden keine
Video-Credits für Bilder verschwendet, die dir nicht gefallen.

**Szenen musst du dir nicht selbst ausdenken/aufschreiben:** Beschreib mir
im Chat einfach kurz deine Videoidee (Thema, ungefähre Anzahl Szenen), dann
schreibe ich dir die einzelne Szenenliste und starte die beiden Schritte für
dich – dafür braucht es kein drittes Tool oder Abo, das mache ich direkt.

## Was Schritt 1 (Bilder) tut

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
API Access / API Keys. Er reicht für beide Schritte (Bilder und Videos) aus.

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

Jetzt schaust du dir die Varianten pro Szene an und wählst die beste aus.

## Schritt 2: Bild-zu-Video (optional)

Trage in einer Auswahl-Datei ein, welche Variante pro Szene du gewählt hast
(siehe `selection.example.txt` als Vorlage), z.B. `video-001-selection.txt`:

```
scene_01: video-001_scene_01_variant_02.jpg
scene_02: video-001_scene_02_variant_01.jpg
...
```

Dann starten:

```bash
python -m src.generate_videos --scenes mein-video-scenes.txt \
    --selection video-001-selection.txt --video-name video-001
```

Ergebnis:

```
output/
  video-001/
    clips/
      video-001_scene_01.mp4
      video-001_scene_02.mp4
      ...
```

Die Reihenfolge entspricht der Szenen-Reihenfolge – direkt in CapCut
importieren und aneinanderreihen.

Als Bewegungs-Prompt pro Clip wird die jeweilige Szenenbeschreibung aus
deiner Szenendatei verwendet. Die Cliplänge ist bei Motion 2.0 nicht frei
einstellbar (typischerweise ~5 Sekunden) – anders als du es von Grok gewohnt
warst. Für längere Szenen: Clip in CapCut verlängern/loopen. Auflösung
steuerst du über `VIDEO_RESOLUTION` in `config.py`.

**Wichtig:** Schritt 2 braucht die Datei `output/<video-name>/image_ids.json`,
die Schritt 1 automatisch anlegt (verknüpft Dateiname mit Leonardos interner
Bild-ID). Deshalb muss Schritt 1 für dieses Video zuerst gelaufen sein, und
die Bilddateien dürfen nicht umbenannt werden.

## Kosten im Blick behalten

- **Schritt 1 (Bilder):** Jeder Aufruf verbraucht Leonardo-Credits
  proportional zu `NUM_IMAGES_PER_SCENE` (Standard: 4) mal Anzahl Szenen.
  Passe den Wert in `config.py` an, wenn du zunächst mit weniger Varianten
  testen willst.
- **Schritt 2 (Videos):** Videos kosten pro Clip mehr Credits als ein
  einzelnes Bild. Deshalb erzeugt `generate_videos.py` bewusst nur genau
  1 Clip pro Szene (die von dir ausgewählte Variante), kein Batch mit
  mehreren Video-Varianten.
