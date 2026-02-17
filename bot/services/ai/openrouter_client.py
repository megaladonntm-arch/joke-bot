from __future__ import annotations

import asyncio
import logging

import aiohttp

logger = logging.getLogger(__name__)


class OpenRouterClient:
    def __init__(self, api_key: str, base_url: str, model: str) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self._session: aiohttp.ClientSession | None = None

    async def start(self) -> None:
        if self._session is None:
            self._session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=45))

    async def close(self) -> None:
        if self._session is not None:
            await self._session.close()
            self._session = None

    async def generate_joke(self, target_name: str) -> str:
        if self._session is None:
            raise RuntimeError("OpenRouterClient is not started")

        prompt = (
            "Siz Telegram guruh uchun juda kuchli qofiyali, ritmik va kulgili hazil yozasiz. "
            "Faqat o'zbek tilida yozing. 4 qator bo'lsin. "
            "Uslub o'tkir bo'lsin, lekin qo'pol haqorat, so'kinish va kamsitish bo'lmasin. "
            "Har qatorda ichki ritm va aniq qofiya bo'lsin, ohangi sahnabop chiqsin. "
            "Izohsiz, disclaimersiz, faqat tayyor hazil matnini qaytaring."
        )

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": prompt},
                {
                    "role": "user",
                    "content": f"Nishon: {target_name}. Super qofiyali, yodda qoladigan hazil yoz.",
                },
            ],
            "temperature": 1.05,
            "max_tokens": 320,
            "reasoning": {"effort": "low"},
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://t.me",
            "X-Title": "uz-joke-bot",
        }

        url = f"{self.base_url}/chat/completions"
        last_error: Exception | None = None

        for attempt in range(1, 4):
            try:
                async with self._session.post(url, json=payload, headers=headers) as response:
                    if response.status >= 400:
                        text = await response.text()
                        raise RuntimeError(f"OpenRouter error {response.status}: {text}")

                    data = await response.json()
                    if data.get("error"):
                        raise RuntimeError(f"OpenRouter response error: {data['error']}")

                    choices = data.get("choices") or []
                    if not choices:
                        raise RuntimeError("OpenRouter returned no choices")

                    message = choices[0].get("message", {})
                    content = message.get("content")
                    finish_reason = choices[0].get("finish_reason")

                    if isinstance(content, str):
                        text_content = content.strip()
                    elif isinstance(content, list):
                        text_content = "".join(
                            part.get("text", "")
                            for part in content
                            if isinstance(part, dict) and part.get("type") == "text"
                        ).strip()
                    else:
                        text_content = ""

                    if not text_content:
                        if finish_reason == "length" and payload["max_tokens"] < 700:
                            payload["max_tokens"] = int(payload["max_tokens"]) + 180
                        raise RuntimeError("OpenRouter returned empty content")

                    return text_content
            except Exception as exc:
                last_error = exc
                if attempt < 3:
                    logger.info("OpenRouter request failed (attempt %s/3): %s", attempt, exc)
                else:
                    logger.warning("OpenRouter request failed (attempt %s/3): %s", attempt, exc)
                if attempt < 3:
                    await asyncio.sleep(attempt)

        raise RuntimeError(f"OpenRouter request failed after retries: {last_error}")
