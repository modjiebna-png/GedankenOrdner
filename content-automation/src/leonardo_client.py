"""Duenner Wrapper um die Leonardo AI REST-API.

Deckt genau das ab, was fuer Schritt 1 (Bild-Batch-Generierung) noetig ist:
- Generierung anfordern (POST /generations)
- Status abfragen, bis die Bilder fertig sind (GET /generations/{id})
- Fertige Bilder herunterladen

Referenz: https://docs.leonardo.ai/reference
"""

from __future__ import annotations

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

    def create_generation(
        self,
        prompt: str,
        model_id: str,
        num_images: int,
        width: int,
        height: int,
        preset_style: str | None = None,
        seed: int | None = None,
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

    def download_image(self, url: str, destination: Path) -> None:
        destination.parent.mkdir(parents=True, exist_ok=True)
        response = self.session.get(url)
        self._raise_for_status(response)
        destination.write_bytes(response.content)

    @staticmethod
    def _raise_for_status(response: requests.Response) -> None:
        if response.ok:
            return
        raise LeonardoAPIError(
            f"Leonardo API Fehler {response.status_code}: {response.text}"
        )
