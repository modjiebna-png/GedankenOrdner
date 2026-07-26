"""Schritt 2: erzeugt aus den pro Szene ausgewaehlten Bildern kurze Videoclips
via Leonardo Motion 2.0 (Bild-zu-Video) - alles im selben Tool/Abo wie Schritt 1.

Voraussetzung: Schritt 1 (src/generate.py) wurde bereits ausgefuehrt und du
hast pro Szene eine Bildvariante ausgewaehlt (siehe selection.example.txt).

Aufruf (aus dem Ordner content-automation/):
    python -m src.generate_videos --scenes scenes.example.txt \
        --selection video-001-selection.txt --video-name video-001
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config
from src.leonardo_client import LeonardoClient, LeonardoAPIError
from src.prompt_builder import load_scenes, load_selection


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


def _load_image_id_map(video_dir: Path) -> dict[str, str]:
    mapping_file = video_dir / "image_ids.json"
    if not mapping_file.exists():
        raise FileNotFoundError(
            f"{mapping_file} nicht gefunden. Wurde Schritt 1 (src/generate.py) "
            "fuer dieses Video schon ausgefuehrt?"
        )
    return json.loads(mapping_file.read_text(encoding="utf-8"))


def main() -> None:
    load_dotenv()
    args = parse_args()

    api_key = os.environ.get("LEONARDO_API_KEY", "")
    client = LeonardoClient(api_key=api_key, base_url=config.LEONARDO_API_BASE_URL)

    scenes = load_scenes(args.scenes)
    selection = load_selection(args.selection)

    video_dir = args.output_dir / args.video_name
    clips_dir = video_dir / "clips"
    image_id_map = _load_image_id_map(video_dir)

    for scene_index, scene_description in enumerate(scenes, start=1):
        scene_label = f"scene_{scene_index:02d}"

        if scene_label not in selection:
            print(f"[{scene_label}] Keine Auswahl gefunden, ueberspringe.", file=sys.stderr)
            continue

        filename = selection[scene_label]
        image_id = image_id_map.get(filename)
        if image_id is None:
            print(
                f"[{scene_label}] FEHLER: Keine Leonardo-Bild-ID fuer '{filename}' gefunden "
                "(image_ids.json aus Schritt 1 pruefen).",
                file=sys.stderr,
            )
            continue

        clip_path = clips_dir / f"{args.video_name}_{scene_label}.mp4"

        print(f"\n[{scene_label}] Bild: {filename}")
        print(f"[{scene_label}] Starte Bild-zu-Video (Motion 2.0) ...")

        try:
            generation_id = client.create_image_to_video(
                image_id=image_id,
                prompt=scene_description,
                resolution=config.VIDEO_RESOLUTION,
                frame_interpolation=config.VIDEO_FRAME_INTERPOLATION,
                prompt_enhance=config.VIDEO_PROMPT_ENHANCE,
            )
            print(f"[{scene_label}] Generierung gestartet (ID: {generation_id}). Warte auf Fertigstellung ...")

            video_url = client.wait_for_video_generation(
                generation_id,
                poll_interval_seconds=config.VIDEO_POLL_INTERVAL_SECONDS,
                timeout_seconds=config.VIDEO_POLL_TIMEOUT_SECONDS,
            )
            client.download_file(video_url, clip_path)
            print(f"[{scene_label}] Gespeichert: {clip_path}")
        except LeonardoAPIError as error:
            print(f"[{scene_label}] FEHLER: {error}", file=sys.stderr)
            continue

    print(f"\nFertig. Clips liegen in: {clips_dir}")
    print("Reihenfolge der Dateien entspricht der Szenen-Reihenfolge - direkt in CapCut importieren.")


if __name__ == "__main__":
    main()
