"""Zentrale Einstellungen für die Gedankenordner Bild-Automatisierung."""

from pathlib import Path

# ---------------------------------------------------------------------------
# CHARAKTER- / STIL-TEMPLATE
# ---------------------------------------------------------------------------
# Dieser Text wird VOR JEDE Szenenbeschreibung gehaengt, damit die Hauptfigur
# und der Bildstil in allen Szenen eines Videos gleich aussehen.
# Beschreibung basiert auf den bisher geposteten "Gedankenordner"-Bildern.
CHARACTER_STYLE_TEMPLATE = (
    "A recurring cartoon main character: a bald man with a smooth, plain, "
    "flesh-toned round head and no hair, extremely minimal flat facial features "
    "(two small simple dot-like eyes, a small simple line mouth, no visible nose "
    "or ears detail), always wearing black rounded sunglasses. He wears a "
    "dusty light-blue button-up shirt with sleeves rolled to the forearms over "
    "a plain white t-shirt, dark charcoal-grey trousers, and white low-top "
    "sneakers. His body and face are drawn in a simplified, flat, smooth-shaded "
    "minimal vector illustration style, in clear visual contrast to a highly "
    "detailed, semi-realistic, painterly digital illustration background with "
    "strong cinematic lighting (e.g. golden hour, dusk, warm sunsets, palm "
    "trees, coastal cityscapes) and rich warm/cool color grading. No visible "
    "text in the image, no photorealistic human faces for the main character."
)

# ---------------------------------------------------------------------------
# CHARAKTER-REFERENZBILD (Leonardo "Character Reference")
# ---------------------------------------------------------------------------
# Zusaetzlich zum Text-Template kann Leonardo ein hochgeladenes Referenzbild
# nutzen, um den Charakter noch konsistenter zu treffen (ControlNet
# "Character Reference", preprocessorId 133). Empfohlen, wenn du schon
# Bildmaterial deines Charakters hast - reduziert Wiederholungen/Credits.
# https://docs.leonardo.ai/docs/generate-images-using-image-to-image-guidance
USE_CHARACTER_REFERENCE = True
CHARACTER_REFERENCE_IMAGE_PATH = Path(__file__).resolve().parent / "character_reference" / "reference.jpg"

# "Low", "Mid" oder "High" - wie stark sich die Generierung am Referenzbild orientiert
CHARACTER_REFERENCE_STRENGTH = "Mid"
CHARACTER_REFERENCE_PREPROCESSOR_ID = 133

# ---------------------------------------------------------------------------
# LEONARDO AI - GENERIERUNGS-PARAMETER
# ---------------------------------------------------------------------------
# Modell-ID: In Leonardo AI unter "API Model IDs" bzw. im Modell-Katalog zu finden.
# https://docs.leonardo.ai/docs/list-of-models
LEONARDO_MODEL_ID = "b24e16ff-06e3-43eb-8d33-4416c2d75876"  # Leonardo Lightning XL (Allround: Fotorealismus bis Illustration)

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

# ---------------------------------------------------------------------------
# LEONARDO MOTION 2.0 - BILD-ZU-VIDEO (Schritt 2)
# ---------------------------------------------------------------------------
# Wandelt ein ausgewaehltes Bild pro Szene in einen kurzen Videoclip um -
# alles im selben Leonardo-Tool/Abo, kein zusaetzlicher Account noetig.
# https://docs.leonardo.ai/docs/generate-with-motion-2-using-generated-images
#
# Clip-Laenge ist bei Motion 2.0 nicht frei einstellbar (typischerweise
# ~5 Sekunden, von Leonardo selbst bestimmt) - anders als du es von Grok
# gewohnt warst. Fuer laengere Szenen: Clip in CapCut verlaengern/loopen.
VIDEO_RESOLUTION = "RESOLUTION_480"  # weitere Optionen siehe Leonardo-Doku, z.B. RESOLUTION_720
VIDEO_FRAME_INTERPOLATION = True
VIDEO_PROMPT_ENHANCE = True

VIDEO_POLL_INTERVAL_SECONDS = 10
VIDEO_POLL_TIMEOUT_SECONDS = 600
