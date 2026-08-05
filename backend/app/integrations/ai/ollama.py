
from typing import Any, Dict, List, Optional
import httpx
from app.core.config import get_settings

class OllamaCloudClient:
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None, model: Optional[str] = None):
        settings = get_settings()
        self.api_key = api_key or settings.ollama_cloud_api_key
        self.base_url = (base_url or settings.ollama_cloud_api_url).rstrip("/")
        self.model = model or settings.ollama_default_model

    @property
    def configured(self) -> bool:
        return bool(self.api_key)

    async def chat(self, messages: List[Dict[str, str]], model: Optional[str] = None, temperature: float = 0.4) -> str:
        if not self.api_key:
            raise RuntimeError("Ollama Cloud API key is not configured")
        payload: Dict[str, Any] = {
            "model": model or self.model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": temperature},
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient(timeout=120.0) as client:
            # Prefer OpenAI-compatible chat endpoint used by Ollama Cloud
            resp = await client.post(f"{self.base_url}/chat", json=payload, headers=headers)
            if resp.status_code == 404:
                resp = await client.post(f"{self.base_url}/chat/completions", json={
                    "model": payload["model"],
                    "messages": messages,
                    "temperature": temperature,
                }, headers=headers)
            resp.raise_for_status()
            data = resp.json()
        if "message" in data and isinstance(data["message"], dict):
            return data["message"].get("content") or ""
        choices = data.get("choices") or []
        if choices:
            return choices[0].get("message", {}).get("content") or ""
        return data.get("response") or ""
