"""Clients HTTP minimaux des API IA (bibliothèque standard, sans dépendance).

- `AnthropicClient` : API Messages d'Anthropic.
- `GeminiClient` : API `generateContent` de Google Gemini, y compris la
  transcription audio native.

Les deux clients exposent `create_message(...)` avec la même forme de réponse
interne, afin que `services/ai_agent.py` reste indépendant du fournisseur.
Les erreurs sont converties en messages compréhensibles. La clé API n'apparaît
jamais dans les messages ni dans les journaux.
"""

from __future__ import annotations

import base64
import json
import socket
import time
import uuid
from typing import Any
from urllib import error, request

ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"
ANTHROPIC_API_VERSION = "2023-06-01"
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models"
# Les modèles Gemini récents « réfléchissent » avant de répondre, ce qui peut
# dépasser le délai maximal. Pour un assistant de chat, on limite ce budget :
# les réponses sont beaucoup plus rapides sans perte utile de qualité.
GEMINI_THINKING_BUDGET = 0
MAX_AUDIO_BYTES = 8 * 1024 * 1024


class LLMError(Exception):
    """Erreur de l'API IA. Le message est destiné à l'utilisateur."""


def _message_for_status(code: int, key_name: str = "ANTHROPIC_API_KEY") -> str:
    if code in (401, 403):
        return f"Clé API invalide ou non autorisée. Vérifiez {key_name} dans le fichier .env."
    if code == 429:
        return "Limite d'utilisation atteinte. Réessayez dans quelques minutes."
    if code == 404:
        return (
            "Le modèle IA configuré n'est pas disponible pour votre clé. "
            "Vérifiez GEMINI_MODEL dans le fichier .env."
        )
    if code == 400:
        return "Le service IA a refusé la requête. Reformulez votre question."
    if code >= 500:
        return "Le service IA est temporairement indisponible. Réessayez plus tard."
    return "Erreur inattendue du service IA."


def _read_json(http_request: request.Request, timeout: float) -> dict[str, Any]:
    key_name = "GEMINI_API_KEY" if "generativelanguage" in http_request.full_url else "ANTHROPIC_API_KEY"
    for attempt in range(2):
        try:
            with request.urlopen(http_request, timeout=timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except error.HTTPError as exc:
            # Surcharge passagère du service : un second essai suffit souvent.
            if exc.code >= 500 and attempt == 0:
                time.sleep(1.0)
                continue
            raise LLMError(_message_for_status(exc.code, key_name)) from None
        except (TimeoutError, socket.timeout):
            raise LLMError("Le service IA n'a pas répondu à temps. Réessayez.") from None
        except error.URLError as exc:
            if isinstance(exc.reason, (TimeoutError, socket.timeout)):
                raise LLMError("Le service IA n'a pas répondu à temps. Réessayez.") from None
            raise LLMError("Connexion au service IA impossible. Vérifiez votre réseau.") from None
        except json.JSONDecodeError:
            raise LLMError("Réponse inattendue du service IA.") from None
    raise LLMError("Le service IA est temporairement indisponible. Réessayez plus tard.")


class AnthropicClient:
    def __init__(self, api_key: str, model: str, timeout: float = 30.0) -> None:
        self._api_key = api_key
        self._model = model
        self._timeout = timeout

    def create_message(
        self,
        *,
        system: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        max_tokens: int = 1024,
    ) -> dict[str, Any]:
        payload = {
            "model": self._model,
            "max_tokens": max_tokens,
            "system": system,
            "messages": messages,
            "tools": tools,
        }
        http_request = request.Request(
            ANTHROPIC_API_URL,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            method="POST",
            headers={
                "content-type": "application/json",
                "x-api-key": self._api_key,
                "anthropic-version": ANTHROPIC_API_VERSION,
            },
        )
        return _read_json(http_request, self._timeout)


def _gemini_type(value: str) -> str:
    return {
        "object": "OBJECT",
        "string": "STRING",
        "integer": "INTEGER",
        "number": "NUMBER",
        "boolean": "BOOLEAN",
        "array": "ARRAY",
    }.get(value, "STRING")


def _gemini_schema(schema: Any) -> Any:
    """Convertit un JSON Schema simple au format attendu par Gemini."""
    if isinstance(schema, list):
        return [_gemini_schema(item) for item in schema]
    if not isinstance(schema, dict):
        return schema
    converted: dict[str, Any] = {}
    for key, value in schema.items():
        if key == "type" and isinstance(value, str):
            converted["type"] = _gemini_type(value)
        elif key == "properties" and isinstance(value, dict):
            converted["properties"] = {
                name: _gemini_schema(property_schema)
                for name, property_schema in value.items()
            }
        elif key == "items":
            converted["items"] = _gemini_schema(value)
        elif key == "enum" and isinstance(value, list):
            # Gemini n'accepte que des valeurs d'énumération de type texte.
            converted["enum"] = [
                item if isinstance(item, str) else str(item) for item in value
            ]
        elif key == "additionalProperties":
            continue
        else:
            converted[key] = value
    return converted


def _gemini_contents(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Traduit les messages au format Anthropic utilisé par l'agent."""
    id_to_name: dict[str, str] = {}
    for message in messages:
        content = message.get("content")
        if message.get("role") == "assistant" and isinstance(content, list):
            for block in content:
                if isinstance(block, dict) and block.get("type") == "tool_use":
                    id_to_name[str(block.get("id", ""))] = str(block.get("name", "tool"))

    contents: list[dict[str, Any]] = []
    for message in messages:
        role = "model" if message.get("role") == "assistant" else "user"
        content = message.get("content")
        parts: list[dict[str, Any]] = []
        if isinstance(content, str):
            if content:
                parts.append({"text": content})
        elif isinstance(content, list):
            for block in content:
                if not isinstance(block, dict):
                    continue
                kind = block.get("type")
                if kind == "text" and block.get("text"):
                    parts.append({"text": block["text"]})
                elif kind == "tool_use":
                    call_part: dict[str, Any] = {
                        "functionCall": {
                            "name": block.get("name", ""),
                            "args": block.get("input") or {},
                        }
                    }
                    # Gemini 3 exige de renvoyer la signature de raisonnement
                    # associée à chaque appel d'outil.
                    signature = block.get("thought_signature")
                    if signature:
                        call_part["thoughtSignature"] = signature
                    parts.append(call_part)
                elif kind == "tool_result":
                    raw = block.get("content", "")
                    try:
                        response = json.loads(raw) if isinstance(raw, str) else raw
                    except (TypeError, json.JSONDecodeError):
                        response = {"result": str(raw)}
                    if not isinstance(response, dict):
                        response = {"result": response}
                    parts.append({
                        "functionResponse": {
                            "name": id_to_name.get(str(block.get("tool_use_id", "")), "tool"),
                            "response": response,
                        }
                    })
        if parts:
            contents.append({"role": role, "parts": parts})
    return contents


class GeminiClient:
    def __init__(self, api_key: str, model: str, timeout: float = 30.0) -> None:
        self._api_key = api_key
        self._model = model
        self._timeout = timeout

    def _post(self, payload: dict[str, Any]) -> dict[str, Any]:
        http_request = request.Request(
            f"{GEMINI_API_URL}/{self._model}:generateContent",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            method="POST",
            headers={
                "content-type": "application/json",
                "x-goog-api-key": self._api_key,
            },
        )
        return _read_json(http_request, self._timeout)

    def create_message(
        self,
        *,
        system: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        max_tokens: int = 1024,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": _gemini_contents(messages),
            "generationConfig": {
                "maxOutputTokens": max_tokens,
                "temperature": 0.4,
                "thinkingConfig": {"thinkingBudget": GEMINI_THINKING_BUDGET},
            },
        }
        if tools:
            payload["tools"] = [{
                "functionDeclarations": [
                    {
                        "name": tool.get("name", ""),
                        "description": tool.get("description", ""),
                        "parameters": _gemini_schema(tool.get("input_schema") or {"type": "object"}),
                    }
                    for tool in tools
                ]
            }]
        try:
            data = self._post(payload)
        except LLMError as exc:
            # Certains anciens modèles refusent `thinkingConfig` : on réessaie
            # sans ce réglage plutôt que d'échouer.
            if "refusé la requête" not in str(exc):
                raise
            payload["generationConfig"].pop("thinkingConfig", None)
            data = self._post(payload)
        feedback = data.get("promptFeedback") or {}
        if feedback.get("blockReason"):
            raise LLMError("Le service IA a bloqué la requête. Reformulez votre question.")
        candidates = data.get("candidates") or []
        if not candidates:
            raise LLMError("Le service IA n'a renvoyé aucune réponse. Réessayez.")
        parts = (candidates[0].get("content") or {}).get("parts") or []
        texts = [part["text"] for part in parts if isinstance(part, dict) and part.get("text")]
        calls = [
            (part["functionCall"], part.get("thoughtSignature"))
            for part in parts
            if isinstance(part, dict) and part.get("functionCall")
        ]
        if calls:
            content: list[dict[str, Any]] = []
            if texts:
                content.append({"type": "text", "text": "\n".join(texts)})
            for call, signature in calls:
                block: dict[str, Any] = {
                    "type": "tool_use",
                    "id": f"call_{uuid.uuid4().hex[:12]}",
                    "name": call.get("name", ""),
                    "input": call.get("args") or {},
                }
                if signature:
                    block["thought_signature"] = signature
                content.append(block)
            return {"stop_reason": "tool_use", "content": content}
        return {
            "stop_reason": "end_turn",
            "content": [{"type": "text", "text": "\n".join(texts).strip()}],
        }

    def transcribe_audio(
        self,
        audio_bytes: bytes,
        *,
        mime_type: str = "audio/wav",
        language: str = "fr",
    ) -> str:
        """Transcrit un court enregistrement audio en texte, via Gemini."""
        if not audio_bytes:
            raise LLMError("L'enregistrement audio est vide.")
        if len(audio_bytes) > MAX_AUDIO_BYTES:
            raise LLMError("L'enregistrement audio est trop long (8 Mo maximum).")
        payload = {
            "contents": [{
                "role": "user",
                "parts": [
                    {
                        "text": (
                            "Transcris fidèlement cet enregistrement en français. "
                            "Renvoie uniquement le texte prononcé, sans commentaire, "
                            "sans guillemets et sans ponctuation ajoutée inutile."
                        )
                    },
                    {
                        "inlineData": {
                            "mimeType": mime_type or "audio/wav",
                            "data": base64.b64encode(audio_bytes).decode("ascii"),
                        }
                    },
                ],
            }],
            "generationConfig": {"maxOutputTokens": 512, "temperature": 0.0},
        }
        data = self._post(payload)
        candidates = data.get("candidates") or []
        if not candidates:
            raise LLMError("La transcription n'a pas pu être obtenue. Réessayez.")
        parts = (candidates[0].get("content") or {}).get("parts") or []
        text = " ".join(part.get("text", "") for part in parts if isinstance(part, dict)).strip()
        if not text:
            raise LLMError("Aucune parole n'a été détectée dans l'enregistrement.")
        return text
