"""Duenner Wrapper um die xAI (Grok Imagine) Bild-zu-Video-API.

Deckt Schritt 2 ab: aus einem bereits generierten/ausgewaehlten Bild einen
kurzen Videoclip erzeugen - der Vorgang, der bisher manuell auf grok.com
gemacht wurde.

Referenz: https://docs.x.ai/developers/model-capabilities/video/image-to-video
"""

from __future__ import annotations

import base64
import mimetypes
import time
from pathlib import Path

import requests


class XaiAPIError(RuntimeError):
    """Wird geworfen, wenn die xAI API einen Fehler zurueckgibt."""


class XaiVideoClient:
    def __init__(self, api_key: str, base_url: str) -> None:
        if not api_key or api_key.startswith("dein-"):
            raise XaiAPIError(
                "Kein gueltiger XAI_API_KEY gefunden. Bitte .env pruefen "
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

    def create_video_from_image(
        self,
        image_path: Path,
        model: str,
        prompt: str,
        duration_seconds: int,
    ) -> str:
        """Startet eine Bild-zu-Video-Generierung und gibt die request_id zurueck."""
        if not image_path.exists():
            raise XaiAPIError(f"Bilddatei nicht gefunden: {image_path}")

        mime_type, _ = mimetypes.guess_type(image_path.name)
        mime_type = mime_type or "image/jpeg"
        image_data = base64.b64encode(image_path.read_bytes()).decode("ascii")
        image_data_uri = f"data:{mime_type};base64,{image_data}"

        payload = {
            "model": model,
            "prompt": prompt,
            "image_url": image_data_uri,
            "duration": duration_seconds,
        }

        response = self.session.post(f"{self.base_url}/videos/generations", json=payload)
        self._raise_for_status(response)

        data = response.json()
        try:
            return data["request_id"]
        except KeyError as exc:
            raise XaiAPIError(
                f"Unerwartete Antwort beim Starten der Video-Generierung: {data}"
            ) from exc

    def wait_for_video(
        self,
        request_id: str,
        poll_interval_seconds: int,
        timeout_seconds: int,
    ) -> str:
        """Fragt den Status ab, bis das Video fertig ist. Gibt die Video-URL zurueck."""
        elapsed = 0
        while elapsed <= timeout_seconds:
            response = self.session.get(f"{self.base_url}/videos/{request_id}")
            self._raise_for_status(response)
            data = response.json()

            status = data.get("status")
            if status == "done":
                video_url = data.get("video_url") or data.get("url")
                if not video_url:
                    raise XaiAPIError(f"Video als 'done' markiert, aber keine URL erhalten: {data}")
                return video_url
            if status == "failed":
                raise XaiAPIError(f"Video-Generierung {request_id} ist fehlgeschlagen: {data}")

            time.sleep(poll_interval_seconds)
            elapsed += poll_interval_seconds

        raise XaiAPIError(
            f"Timeout: Video-Generierung {request_id} war nach {timeout_seconds}s "
            "immer noch nicht fertig."
        )

    def download_video(self, url: str, destination: Path) -> None:
        destination.parent.mkdir(parents=True, exist_ok=True)
        response = self.session.get(url)
        self._raise_for_status(response)
        destination.write_bytes(response.content)

    @staticmethod
    def _raise_for_status(response: requests.Response) -> None:
        if response.ok:
            return
        raise XaiAPIError(f"xAI API Fehler {response.status_code}: {response.text}")
