"""Baut aus Charakter-/Stil-Template und Szenenbeschreibung den vollstaendigen Prompt."""

from __future__ import annotations

from pathlib import Path


def build_prompt(character_style_template: str, scene_description: str) -> str:
    return f"{character_style_template} Scene: {scene_description.strip()}"


def load_scenes(scenes_file: Path) -> list[str]:
    """Liest Szenenbeschreibungen aus einer Textdatei, eine Szene pro Zeile.

    Leere Zeilen und Zeilen, die mit '#' beginnen (Kommentare), werden ignoriert.
    """
    if not scenes_file.exists():
        raise FileNotFoundError(f"Szenendatei nicht gefunden: {scenes_file}")

    scenes = []
    for line in scenes_file.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        scenes.append(stripped)

    if not scenes:
        raise ValueError(f"Keine Szenen in {scenes_file} gefunden.")

    return scenes


def load_selection(selection_file: Path) -> dict[str, str]:
    """Liest, welches Bild pro Szene fuer Schritt 2 (Bild-zu-Video) ausgewaehlt wurde.

    Format pro Zeile: "scene_01: dateiname.jpg"
    Leere Zeilen und Kommentare ('#') werden ignoriert.
    """
    if not selection_file.exists():
        raise FileNotFoundError(f"Auswahl-Datei nicht gefunden: {selection_file}")

    selection: dict[str, str] = {}
    for line in selection_file.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" not in stripped:
            raise ValueError(
                f"Ungueltige Zeile in {selection_file}: '{stripped}' "
                "(erwartet: 'scene_01: dateiname.jpg')"
            )
        scene_label, filename = stripped.split(":", 1)
        selection[scene_label.strip()] = filename.strip()

    if not selection:
        raise ValueError(f"Keine Auswahl in {selection_file} gefunden.")

    return selection
