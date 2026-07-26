"""Zentrale Einstellungen für die Gedankenordner Bild-Automatisierung."""

# ---------------------------------------------------------------------------
# CHARAKTER- / STIL-TEMPLATE
# ---------------------------------------------------------------------------
# Dieser Text wird VOR JEDE Szenenbeschreibung gehaengt, damit die Hauptfigur
# und der Bildstil in allen Szenen eines Videos gleich aussehen.
#
# Das hier ist erst ein Platzhalter - bitte gemeinsam anpassen:
# 1. Aussehen der Figur (Form, Farben, typische Merkmale)
# 2. Bildstil (z.B. "flat 2D animation", "soft gradients", bestimmte Farbpalette)
# 3. Dinge, die IMMER vermieden werden sollen (z.B. Text im Bild, realistische Gesichter)
CHARACTER_STYLE_TEMPLATE = (
    "A recurring animated main character for a science/psychology content channel, "
    "flat 2D vector animation style, soft rounded shapes, warm minimal color palette, "
    "no visible text in the image, no photorealistic faces, clean simple background. "
    "Character: [HIER: feste Beschreibung der Figur eintragen, z.B. Farbe, Form, Kleidung]. "
    "Style reference: [HIER: Stil-Stichworte eintragen]."
)

# ---------------------------------------------------------------------------
# LEONARDO AI - GENERIERUNGS-PARAMETER
# ---------------------------------------------------------------------------
# Modell-ID: In Leonardo AI unter "API Model IDs" bzw. im Modell-Katalog zu finden.
# https://docs.leonardo.ai/docs/list-of-models
LEONARDO_MODEL_ID = "e71a1c2f-4f80-4800-934f-2c68979d8cc8"  # Platzhalter, bitte pruefen/anpassen

# Fixer Seed sorgt fuer mehr Konsistenz zwischen den Szenen eines Videos.
# 0 bis 2147483638 laut Leonardo-Doku. None = zufaelliger Seed pro Aufruf.
FIXED_SEED = 12345

# presetStyle: z.B. "DYNAMIC", "ANIME", "CINEMATIC", "ILLUSTRATION" - siehe Leonardo-Doku
PRESET_STYLE = "ILLUSTRATION"

# Bildgroesse (Achtung: Leonardo erlaubt nur bestimmte Kombinationen je Modell)
IMAGE_WIDTH = 768
IMAGE_HEIGHT = 1024  # Hochformat, passt zu Reels/TikTok/Shorts

# Anzahl Bildvarianten, die PRO SZENE auf einmal angefragt werden
NUM_IMAGES_PER_SCENE = 4

# Wie oft (Sekunden) der Status abgefragt wird, bis die Bilder fertig sind
POLL_INTERVAL_SECONDS = 5
POLL_TIMEOUT_SECONDS = 300

LEONARDO_API_BASE_URL = "https://cloud.leonardo.ai/api/rest/v1"
