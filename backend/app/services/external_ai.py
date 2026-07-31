from __future__ import annotations

import base64
from pathlib import Path
from typing import Any

import httpx

from app.core.config import Settings


class ExternalAIError(RuntimeError):
    pass


class ExternalAIClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        prompt_path = Path(__file__).resolve().parent.parent / "prompts" / "system_prompt.txt"
        self.system_prompt = prompt_path.read_text(encoding="utf-8")

    async def analyze(
        self,
        image_bytes: bytes,
        mime_type: str,
        mock_result: dict[str, Any],
    ) -> dict[str, Any]:
        if not self.settings.generic_ai_api_url:
            raise ExternalAIError("GENERIC_AI_API_URL이 설정되지 않았습니다.")

        headers = {"Content-Type": "application/json"}
        if self.settings.generic_ai_api_key:
            headers["Authorization"] = f"Bearer {self.settings.generic_ai_api_key}"

        payload = {
            "system_prompt": self.system_prompt,
            "image_base64": base64.b64encode(image_bytes).decode("ascii"),
            "mime_type": mime_type,
            "fallback_result": mock_result,
            "response_format": "json",
        }

        try:
            async with httpx.AsyncClient(timeout=self.settings.generic_ai_timeout_seconds) as client:
                response = await client.post(
                    self.settings.generic_ai_api_url,
                    headers=headers,
                    json=payload,
                )
                response.raise_for_status()
                data = response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise ExternalAIError(f"외부 AI 호출 실패: {exc}") from exc

        result = data.get("result", data) if isinstance(data, dict) else None
        if not isinstance(result, dict):
            raise ExternalAIError("외부 AI 응답이 JSON 객체가 아닙니다.")
        return result
