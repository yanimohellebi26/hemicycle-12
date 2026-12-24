"""Client Gemini minimal (Vertex AI) de la séance en direct.

Même interface que ``LiteLLMRouter`` (protocole ``LLMRouter``), sans LiteLLM : la fonction
en ligne reste légère. Un seul modèle, une relance sur une erreur passagère, un délai court.
"""

from __future__ import annotations

import asyncio
from collections.abc import Mapping

import httpx

from src.models.debate import SystemConfig
from src.router.base import CompletionResult, RouterError

DEFAULT_MODEL = "gemini-3.5-flash"
CALL_TIMEOUT_S = 12.0
RETRY_WAIT_S = 1.0
# Dollars par jeton (entrée, sortie), tarif public relevé dans LiteLLM en décembre 2026.
PRICES = {"gemini-3.5-flash": (1.5e-6, 9e-6)}


class GeminiRouter:
    """Appelle Gemini par le point d'accès compatible OpenAI de Vertex AI."""

    def __init__(
        self,
        api_key: str,
        project: str,
        location: str = "global",
        model: str = DEFAULT_MODEL,
        *,
        client: httpx.AsyncClient,
    ) -> None:
        self.model = model.removeprefix("google/")
        host = "aiplatform" if location == "global" else f"{location}-aiplatform"
        self._url = (
            f"https://{host}.googleapis.com/v1/projects/{project}/locations/{location}"
            "/endpoints/openapi/chat/completions"
        )
        self._headers = {"x-goog-api-key": api_key}
        self._client = client

    @classmethod
    def from_env(cls, env: Mapping[str, str], client: httpx.AsyncClient) -> GeminiRouter | None:
        """``None`` sans clé : le site garde alors ses séances enregistrées."""
        key, project = (env.get(n, "").strip() for n in ("VERTEX_API_KEY", "VERTEX_PROJECT"))
        if not key or not project:
            return None
        return cls(
            key,
            project,
            env.get("VERTEX_LOCATION", "").strip() or "global",
            env.get("GEMINI_MODEL", "").strip() or DEFAULT_MODEL,
            client=client,
        )

    async def complete(
        self,
        agent: SystemConfig,
        prompt: str,
        *,
        temperature: float,
        max_tokens: int,
        json_mode: bool = True,
    ) -> CompletionResult:
        body: dict = {
            "model": f"google/{self.model}",
            "messages": [
                {"role": "system", "content": agent.system_prompt},
                {"role": "user", "content": prompt},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
            "reasoning_effort": "minimal",  # sinon la réflexion consomme max_tokens
        }
        if json_mode:
            body["response_format"] = {"type": "json_object"}
        error = ""
        for attempt in range(2):
            if attempt:
                await asyncio.sleep(RETRY_WAIT_S)
            try:
                response = await self._client.post(
                    self._url, json=body, headers=self._headers, timeout=CALL_TIMEOUT_S
                )
            except httpx.HTTPError as exc:
                error = type(exc).__name__
                continue
            if response.status_code == 200:
                return self._result(agent, response, retries=attempt)
            # Le corps de l'erreur peut nommer le projet Google : seul le code est gardé.
            error = f"HTTP {response.status_code}"
            if response.status_code != 429 and response.status_code < 500:
                break
        raise RouterError(f"{self.model} : {error}")

    def _result(
        self, agent: SystemConfig, response: httpx.Response, *, retries: int
    ) -> CompletionResult:
        try:
            data = response.json()
            content = data["choices"][0]["message"].get("content") or ""
        except (ValueError, KeyError, IndexError, TypeError, AttributeError) as exc:
            raise RouterError(f"{self.model} : réponse illisible") from exc
        usage = data.get("usage") or {}
        tokens_in = int(usage.get("prompt_tokens") or 0)
        tokens_out = max(
            int(usage.get("completion_tokens") or 0),
            int(usage.get("total_tokens") or 0) - tokens_in,  # réflexion comprise
        )
        price_in, price_out = PRICES.get(self.model, (0.0, 0.0))
        return CompletionResult(
            agent_id=agent.agent_id,
            model=self.model,
            content=content,
            input_tokens=tokens_in,
            output_tokens=tokens_out,
            cost_usd=tokens_in * price_in + tokens_out * price_out,
            retries=retries,
            served_by="vertex",
        )
