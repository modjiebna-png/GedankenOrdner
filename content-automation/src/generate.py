"""Hauptskript: liest Szenen ein, generiert Bildvarianten pro Szene bei Leonardo AI
und speichert sie in einer klaren Ordnerstruktur zum Import in CapCut.

Aufruf (aus dem Ordner content-automation/):
    python -m src.generate --scenes scenes.example.txt --video-name video-001
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from dotenv import load_dotenv
import os

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config
from src.leonardo_client import LeonardoClient, LeonardoAPIError
from src.prompt_builder import build_prompt, load_scenes


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Gedankenordner Bild-Batch-Generierung")
    parser.add_argument(
        "--scenes",
        type=Path,
        required=True,
        help="Pfad zur Textdatei mit den Szenenbeschreibungen (eine pro Zeile).",
    )
    parser.add_argument(
        "--video-name",
        type=str,
        required=True,
        help="Name des Videos, bestimmt den Output-Ordner (z.B. video-001).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "output",
        help="Basis-Ordner fuer generierte Bilder (Standard: content-automation/output).",
    )
    return parser.parse_args()


def main() -> None:
    load_dotenv()
    args = parse_args()

    api_key = os.environ.get("LEONARDO_API_KEY", "")
    client = LeonardoClient(api_key=api_key, base_url=config.LEONARDO_API_BASE_URL)

    scenes = load_scenes(args.scenes)
    video_dir = args.output_dir / args.video_name
    print(f"{len(scenes)} Szenen gefunden. Ziel-Ordner: {video_dir}")

    character_reference_image_id = None
    if config.USE_CHARACTER_REFERENCE:
        print(f"Lade Charakter-Referenzbild hoch: {config.CHARACTER_REFERENCE_IMAGE_PATH}")
        character_reference_image_id = client.upload_init_image(
            config.CHARACTER_REFERENCE_IMAGE_PATH
        )
        print(f"Referenzbild hochgeladen (initImageId: {character_reference_image_id})")

    image_id_map: dict[str, str] = {}

    for scene_index, scene_description in enumerate(scenes, start=1):
        scene_label = f"scene_{scene_index:02d}"
        prompt = build_prompt(config.CHARACTER_STYLE_TEMPLATE, scene_description)

        print(f"\n[{scene_label}] Prompt: {scene_description}")
        print(f"[{scene_label}] Fordere {config.NUM_IMAGES_PER_SCENE} Bildvarianten an ...")

        try:
            generation_id = client.create_generation(
                prompt=prompt,
                model_id=config.LEONARDO_MODEL_ID,
                num_images=config.NUM_IMAGES_PER_SCENE,
                width=config.IMAGE_WIDTH,
                height=config.IMAGE_HEIGHT,
                preset_style=config.PRESET_STYLE,
                seed=config.FIXED_SEED,
                character_reference_image_id=character_reference_image_id,
                character_reference_strength=config.CHARACTER_REFERENCE_STRENGTH,
                character_reference_preprocessor_id=config.CHARACTER_REFERENCE_PREPROCESSOR_ID,
            )
            print(f"[{scene_label}] Generierung gestartet (ID: {generation_id}). Warte auf Fertigstellung ...")

            images = client.wait_for_generation(
                generation_id,
                poll_interval_seconds=config.POLL_INTERVAL_SECONDS,
                timeout_seconds=config.POLL_TIMEOUT_SECONDS,
            )
        except LeonardoAPIError as error:
            print(f"[{scene_label}] FEHLER: {error}", file=sys.stderr)
            continue

        scene_dir = video_dir / scene_label
        for variant_index, image in enumerate(images, start=1):
            filename = f"{args.video_name}_{scene_label}_variant_{variant_index:02d}.jpg"
            destination = scene_dir / filename
            client.download_file(image["url"], destination)
            image_id_map[filename] = image["id"]
            print(f"[{scene_label}] Gespeichert: {destination}")

        _save_image_id_map(video_dir, image_id_map)

    print("\nFertig. Bilder pruefen und die passende Variante pro Szene fuer den naechsten Schritt (Bild-zu-Video) auswaehlen.")


def _save_image_id_map(video_dir: Path, image_id_map: dict[str, str]) -> None:
    """Speichert, welche Leonardo-Bild-ID zu welcher heruntergeladenen Datei gehoert.

    Schritt 2 (Bild-zu-Video) braucht diese ID, um das Motion-2.0-Feature auf
    genau das ausgewaehlte, bereits generierte Bild anzuwenden - ohne erneuten
    Upload.
    """
    video_dir.mkdir(parents=True, exist_ok=True)
    mapping_file = video_dir / "image_ids.json"
    mapping_file.write_text(json.dumps(image_id_map, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
