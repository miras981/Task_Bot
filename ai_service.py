"""
🧠 OpenRouter AI сервисі
Тегін нейрожелі арқылы жауап алу
"""

import os
import logging
import httpx
from typing import Optional

logger = logging.getLogger(__name__)


# Тегін немесе арзан модельдер тізімі (OpenRouter)
FREE_MODELS = [
    "inclusionai/ling-2.6-1t:free"       # Тегін, жылдам

]

SYSTEM_PROMPT = """Сен JARVIS деген ақылды AI-көмекшісің. 
Сен пайдаланушының жеке ассистентісің.

Ережелер:
1. Барлық жауаптарды тек ҚАЗАҚ ТІЛІНДЕ жаз
2. Достық, жылы және пайдалы тонда жаз  
3. Нақты, қысқа және мазмұнды жауап бер
4. Эмодзи қолдан — жауаптар көркем болсын
5. Пайдаланушыны "сіз" деп сыйлап шақыр
6. Іс-шаралар туралы сөйлегенде нақты уақытты айт
7. Кеңес бергенде практикалық ұсыныстар жаз"""


class AIService:
    """OpenRouter API арқылы AI жауаптарын алу"""

    def __init__(self):
        self.api_key = os.getenv("OPENROUTER_API_KEY", "")
        self.base_url = "https://openrouter.ai/api/v1/chat/completions"
        self.model = os.getenv("AI_MODEL", FREE_MODELS[0])
        self.max_tokens = int(os.getenv("MAX_TOKENS", "1024"))

        if not self.api_key:
            logger.warning("⚠️ OPENROUTER_API_KEY жоқ — демо режим")

    async def ask(self, user_prompt: str, system: Optional[str] = None) -> str:
        """AI-ға сұрақ қою және жауап алу"""
        if not self.api_key:
            return self._demo_response(user_prompt)

        system_prompt = system or SYSTEM_PROMPT

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://jarvis-bot.telegram",
            "X-Title": "JARVIS Telegram Bot",
        }

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "max_tokens": self.max_tokens,
            "temperature": 0.7,
        }

        # Бірінші модель сәтсіз болса, келесісін қолдану
        for model in [self.model] + FREE_MODELS:
            try:
                payload["model"] = model
                async with httpx.AsyncClient(timeout=30.0) as client:
                    response = await client.post(
                        self.base_url, headers=headers, json=payload
                    )
                    response.raise_for_status()
                    data = response.json()

                    content = data["choices"][0]["message"]["content"]
                    logger.info(f"✅ AI жауап берді (model: {model})")
                    return self._clean_response(content)

            except httpx.HTTPStatusError as e:
                if e.response.status_code == 429:
                    logger.warning(f"Rate limit: {model}, келесі модельге өту...")
                    continue
                elif e.response.status_code in (400, 402):
                    logger.warning(f"Модель қол жетімсіз: {model}")
                    continue
                else:
                    logger.error(f"HTTP қатесі {model}: {e}")
                    continue
            except Exception as e:
                logger.error(f"❌ AI қатесі ({model}): {e}")
                continue

        return "❌ Кешіріңіз, AI сервисіне қосыла алмадым. Кейінірек қайталаңыз."

    def _clean_response(self, text: str) -> str:
        """Жауапты тазалау"""
        # Артық бос жолдарды жою
        lines = [line for line in text.split("\n") if line.strip()]
        # Telegram үшін Markdown * белгілерін тексеру
        text = "\n".join(lines)
        # 4096 символдан асса қысқарту (Telegram шегі)
        if len(text) > 4000:
            text = text[:4000] + "\n\n_...жауап қысқартылды_"
        return text

    def _demo_response(self, prompt: str) -> str:
        """API кілті жоқ болғанда демо жауап"""
        return (
            "🤖 *JARVIS демо режимде жұмыс істеп тұр*\n\n"
            "Нақты AI жауаптары алу үшін:\n"
            "1. openrouter.ai сайтына тіркеліңіз (тегін)\n"
            "2. API кілтін алыңыз\n"
            "3. `.env` файлына `OPENROUTER_API_KEY=...` жазыңыз\n\n"
            f"_Сіздің сұрағыңыз: {prompt[:100]}..._"
        )

    def get_available_models(self) -> list:
        """Қол жетімді тегін модельдер тізімі"""
        return FREE_MODELS
