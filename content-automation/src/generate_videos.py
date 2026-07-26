"""Schritt 2: erzeugt aus den pro Szene ausgewaehlten Bildern kurze Videoclips
via xAI Grok Imagine (Bild-zu-Video) - der Vorgang, der bisher manuell auf
grok.com gemacht wurde.

Voraussetzung: Schritt 1 (src/generate.py) wurde bereits ausgefuehrt und du
hast pro Szene eine Bildvariante ausgewaehlt (siehe selection.example.txt).

Aufruf (aus dem Ordner content-automation/):
    python -m src.generate_videos --scenes scenes.example.txt \
        --selection video-001-selection.txt --video-name video-001
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config
from src.prompt_builder import load_scenes, load_selection
from src.xai_video_client import XaiVideoClient, XaiAPIError


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Gedankenordner Bild-zu-Video (Schritt 2)")
    parser.add_argument(
        "--scenes",
        type=Path,
        required=True,
        help="Gleiche Szenendatei wie in Schritt 1 (liefert den Bewegungs-Prompt pro Szene).",
    )
    parser.add_argument(
        "--selection",
        type=Path,
        required=True,
        help="Datei mit dem ausgewaehlten Bild pro Szene (siehe selection.example.txt).",
    )
    parser.add_argument(
        "--video-name",
        type=str,
        required=True,
        help="Muss dem --video-name aus Schritt 1 entsprechen.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "output",
        help="Basis-Ordner, in dem Schritt 1 die Bilder abgelegt hat.",
    )
    return parser.parse_args()


def main() -> None:
    load_dotenv()
    args = parse_args()

    api_key = os.environ.get("XAI_API_KEY", "")
    client = XaiVideoClient(api_key=api_key, base_url=config.XAI_API_BASE_URL)

    scenes = load_scenes(args.scenes)
    selection = load_selection(args.selection)

    video_dir = args.output_dir / args.video_name
    clips_dir = video_dir / "clips"

    for scene_index, scene_description in enumerate(scenes, start=1):
        scene_label = f"scene_{scene_index:02d}"

        if scene_label not in selection:
            print(f"[{scene_label}] Keine Auswahl gefunden, ueberspringe.", file=sys.stderr)
            continue

        image_path = video_dir / scene_label / selection[scene_label]
        clip_path = clips_dir / f"{args.video_name}_{scene_label}.mp4"

        print(f"\n[{scene_label}] Bild: {image_path.name}")
        print(f"[{scene_label}] Starte Bild-zu-Video ({config.VIDEO_DURATION_SECONDS}s) ...")

        try:
            request_id = client.create_video_from_image(
                image_path=image_path,
                model=config.XAI_VIDEO_MODEL,
                prompt=scene_description,
                duration_seconds=config.VIDEO_DURATION_SECONDS,
            )
            print(f"[{scene_label}] Generierung gestartet (ID: {request_id}). Warte auf Fertigstellung ...")

            video_url = client.wait_for_video(
                request_id,
                poll_interval_seconds=config.VIDEO_POLL_INTERVAL_SECONDS,
                timeout_seconds=config.VIDEO_POLL_TIMEOUT_SECONDS,
            )
            client.download_video(video_url, clip_path)
            print(f"[{scene_label}] Gespeichert: {clip_path}")
        except XaiAPIError as error:
            print(f"[{scene_label}] FEHLER: {error}", file=sys.stderr)
            continue

    print(f"\nFertig. Clips liegen in: {clips_dir}")
    print("Reihenfolge der Dateien entspricht der Szenen-Reihenfolge - direkt in CapCut importieren.")


if __name__ == "__main__":
    main()
