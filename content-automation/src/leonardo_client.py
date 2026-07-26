"""Duenner Wrapper um die Leonardo AI REST-API.

Deckt Schritt 1 (Bild-Batch-Generierung) und Schritt 2 (Bild-zu-Video via
Motion 2.0) ab - beides im selben Tool/Abo:
- Bild-Generierung anfordern (POST /generations)
- Status abfragen, bis die Bilder fertig sind (GET /generations/{id})
- Fertige Bilder herunterladen
- Bild-zu-Video anfordern (POST /generations-image-to-video)
- Fertige Clips herunterladen

Referenz: https://docs.leonardo.ai/reference
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import requests


class LeonardoAPIError(RuntimeError):
    """Wird geworfen, wenn die Leonardo API einen Fehler zurueckgibt."""


class LeonardoClient:
    def __init__(self, api_key: str, base_url: str) -> None:
        if not api_key or api_key.startswith("dein-"):
            raise LeonardoAPIError(
                "Kein gueltiger LEONARDO_API_KEY gefunden. Bitte .env pruefen "
                "(siehe .env.example)."
            )
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            }
        )

    def upload_init_image(self, image_path: Path) -> str:
        """Laedt ein lokales Bild als Init-Image hoch und gibt dessen initImageId zurueck.

        Ablauf laut Leonardo-Doku (POST /init-image):
        1. Presigned-Upload-Daten anfordern
        2. Bild direkt zur presigned URL hochladen (ohne Auth-Header)
        """
        if not image_path.exists():
            raise LeonardoAPIError(f"Referenzbild nicht gefunden: {image_path}")

        extension = image_path.suffix.lstrip(".").lower()
        response = self.session.post(
            f"{self.base_url}/init-image", json={"extension": extension}
        )
        self._raise_for_status(response)
        data = response.json()

        try:
            upload_details = data["uploadInitImage"]
            image_id = upload_details["id"]
            upload_url = upload_details["url"]
            fields = json.loads(upload_details["fields"])
        except (KeyError, TypeError) as exc:
            raise LeonardoAPIError(
                f"Unerwartete Antwort beim Vorbereiten des Bild-Uploads: {data}"
            ) from exc

        with image_path.open("rb") as file_handle:
            upload_response = requests.post(
                upload_url,
                data=fields,
                files={"file": file_handle},
            )
        self._raise_for_status(upload_response)

        return image_id

    def create_generation(
        self,
        prompt: str,
        model_id: str,
        num_images: int,
        width: int,
        height: int,
        preset_style: str | None = None,
        seed: int | None = None,
        character_reference_image_id: str | None = None,
        character_reference_strength: str = "Mid",
        character_reference_preprocessor_id: int = 133,
    ) -> str:
        """Fordert eine neue Bild-Generierung an und gibt die generationId zurueck."""
        payload = {
            "prompt": prompt,
            "modelId": model_id,
            "num_images": num_images,
            "width": width,
            "height": height,
        }
        if preset_style:
            payload["presetStyle"] = preset_style
        if seed is not None:
            payload["seed"] = seed
        if character_reference_image_id is not None:
            payload["controlnets"] = [
                {
                    "initImageId": character_reference_image_id,
                    "initImageType": "UPLOADED",
                    "preprocessorId": character_reference_preprocessor_id,
                    "strengthType": character_reference_strength,
                }
            ]

        response = self.session.post(f"{self.base_url}/generations", json=payload)
        self._raise_for_status(response)

        data = response.json()
        try:
            return data["sdGenerationJob"]["generationId"]
        except KeyError as exc:
            raise LeonardoAPIError(
                f"Unerwartete Antwort beim Erstellen der Generierung: {data}"
            ) from exc

    def wait_for_generation(
        self,
        generation_id: str,
        poll_interval_seconds: int,
        timeout_seconds: int,
    ) -> list[dict]:
        """Fragt den Status ab, bis die Generierung fertig ist.

        Gibt eine Liste von {"id": ..., "url": ...} fuer jedes fertige Bild zurueck.
        """
        elapsed = 0
        while elapsed <= timeout_seconds:
            response = self.session.get(f"{self.base_url}/generations/{generation_id}")
            self._raise_for_status(response)
            data = response.json()

            generation = data.get("generations_by_pk", {})
            status = generation.get("status")

            if status == "COMPLETE":
                images = generation.get("generated_images", [])
                return [{"id": img["id"], "url": img["url"]} for img in images]
            if status == "FAILED":
                raise LeonardoAPIError(f"Generierung {generation_id} ist fehlgeschlagen.")

            time.sleep(poll_interval_seconds)
            elapsed += poll_interval_seconds

        raise LeonardoAPIError(
            f"Timeout: Generierung {generation_id} war nach {timeout_seconds}s "
            "immer noch nicht fertig."
        )

    def download_file(self, url: str, destination: Path) -> None:
        destination.parent.mkdir(parents=True, exist_ok=True)
        response = self.session.get(url)
        self._raise_for_status(response)
        destination.write_bytes(response.content)

    def create_image_to_video(
        self,
        image_id: str,
        prompt: str,
        resolution: str = "RESOLUTION_480",
        frame_interpolation: bool = True,
        prompt_enhance: bool = True,
    ) -> str:
        """Startet Motion 2.0 (Bild-zu-Video) fuer ein bereits generiertes Bild.

        `image_id` ist die Bild-ID aus `wait_for_generation()` (NICHT die
        generationId der Bild-Generierung selbst) - siehe Leonardo-Doku.
        """
        payload = {
            "imageId": image_id,
            "imageType": "GENERATED",
            "prompt": prompt,
            "resolution": resolution,
            "frameInterpolation": frame_interpolation,
            "promptEnhance": prompt_enhance,
        }
        response = self.session.post(
            f"{self.base_url}/generations-image-to-video", json=payload
        )
        self._raise_for_status(response)

        data = response.json()
        generation_id = self._find_generation_id(data)
        if generation_id is None:
            raise LeonardoAPIError(
                f"Unerwartete Antwort beim Starten der Bild-zu-Video-Generierung: {data}"
            )
        return generation_id

    @staticmethod
    def _find_generation_id(data: object) -> str | None:
        """Sucht rekursiv nach einem 'generationId'-Feld in der Antwort.

        Leonardo verschachtelt generationId je nach Endpoint unter
        unterschiedlichen Wrapper-Keys (z.B. 'sdGenerationJob' bei Bildern).
        Diese Suche macht den Code robust gegenueber dem genauen
        Wrapper-Namen bei /generations-image-to-video.
        """
        if isinstance(data, dict):
            if "generationId" in data:
                return data["generationId"]
            for value in data.values():
                found = LeonardoClient._find_generation_id(value)
                if found is not None:
                    return found
        return None

    def wait_for_video_generation(
        self,
        generation_id: str,
        poll_interval_seconds: int,
        timeout_seconds: int,
    ) -> str:
        """Wartet, bis Motion 2.0 fertig ist, und gibt die Video-URL zurueck."""
        elapsed = 0
        while elapsed <= timeout_seconds:
            response = self.session.get(f"{self.base_url}/generations/{generation_id}")
            self._raise_for_status(response)
            data = response.json()

            generation = data.get("generations_by_pk", {})
            status = generation.get("status")

            if status == "FAILED":
                raise LeonardoAPIError(
                    f"Bild-zu-Video-Generierung {generation_id} ist fehlgeschlagen."
                )

            images = generation.get("generated_images", [])
            if images:
                video_url = images[0].get("motionMP4URL")
                if video_url:
                    return video_url

            time.sleep(poll_interval_seconds)
            elapsed += poll_interval_seconds

        raise LeonardoAPIError(
            f"Timeout: Bild-zu-Video-Generierung {generation_id} war nach "
            f"{timeout_seconds}s immer noch nicht fertig."
        )

    @staticmethod
    def _raise_for_status(response: requests.Response) -> None:
        if response.ok:
            return
        raise LeonardoAPIError(
            f"Leonardo API Fehler {response.status_code}: {response.text}"
        )
