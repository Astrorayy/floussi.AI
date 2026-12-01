"""Tests des clients IA : conversion Gemini, appels d'outils et transcription audio."""

import base64
import json
from urllib import error, request

import pytest

from services import llm_client
from services.llm_client import GeminiClient, LLMError


def test_gemini_schema_converts_json_schema_types():
    schema = {
        "type": "object",
        "properties": {
            "montant": {"type": "string"},
            "dans_jours": {"type": "integer"},
            "options": {"type": "array", "items": {"type": "number"}},
            "actif": {"type": "boolean"},
            "horizon": {"type": "integer", "enum": [30, 60, 90]},
            "libre": {},
        },
        "required": ["montant"],
        "additionalProperties": False,
    }
    converted = llm_client._gemini_schema(schema)
    assert converted["type"] == "OBJECT"
    assert converted["properties"]["montant"]["type"] == "STRING"
    assert converted["properties"]["dans_jours"]["type"] == "INTEGER"
    assert converted["properties"]["options"]["items"]["type"] == "NUMBER"
    assert converted["properties"]["actif"]["type"] == "BOOLEAN"
    # Gemini n'accepte que des valeurs d'énumération textuelles.
    assert converted["properties"]["horizon"]["enum"] == ["30", "60", "90"]
    assert converted["properties"]["libre"] == {}
    assert converted["required"] == ["montant"]
    assert "additionalProperties" not in converted


def test_all_assistant_tool_schemas_use_gemini_types():
    from services.ai_agent import available_tools

    def check(node):
        if isinstance(node, dict):
            if "type" in node:
                assert node["type"] in {
                    "OBJECT", "STRING", "INTEGER", "NUMBER", "BOOLEAN", "ARRAY"
                }
            for value in node.values():
                check(value)
        elif isinstance(node, list):
            for item in node:
                check(item)

    for profile in ("student", "individual", "business"):
        for tool in available_tools(profile).values():
            check(llm_client._gemini_schema(tool.schema))


def test_gemini_contents_translate_tool_use_and_results():
    messages = [
        {"role": "user", "content": "Bonjour"},
        {
            "role": "assistant",
            "content": [
                {"type": "text", "text": "Je vérifie."},
                {"type": "tool_use", "id": "t1", "name": "get_financial_summary", "input": {}},
            ],
        },
        {
            "role": "user",
            "content": [
                {
                    "type": "tool_result",
                    "tool_use_id": "t1",
                    "content": json.dumps({"resume": ["solde ok"]}, ensure_ascii=False),
                }
            ],
        },
    ]
    contents = llm_client._gemini_contents(messages)
    assert contents[0] == {"role": "user", "parts": [{"text": "Bonjour"}]}
    assert contents[1]["role"] == "model"
    assert {"text": "Je vérifie."} in contents[1]["parts"]
    assert {
        "functionCall": {"name": "get_financial_summary", "args": {}}
    } in contents[1]["parts"]
    response = contents[2]["parts"][0]["functionResponse"]
    assert response["name"] == "get_financial_summary"
    assert response["response"] == {"resume": ["solde ok"]}


def test_gemini_contents_tolerate_invalid_tool_result_json():
    messages = [
        {
            "role": "user",
            "content": [
                {"type": "tool_result", "tool_use_id": "inconnu", "content": "pas du json"}
            ],
        }
    ]
    response = llm_client._gemini_contents(messages)[0]["parts"][0]["functionResponse"]
    assert response == {"name": "tool", "response": {"result": "pas du json"}}


def test_gemini_create_message_builds_payload_and_reads_text(monkeypatch):
    client = GeminiClient("cle-test", "gemini-test", 12.0)
    captured = {}

    def fake_post(payload):
        captured.update(payload)
        return {"candidates": [{"content": {"parts": [{"text": "Bonjour, je peux aider."}]}}]}

    monkeypatch.setattr(client, "_post", fake_post)
    reply = client.create_message(
        system="Tu es Floussi.",
        messages=[{"role": "user", "content": "Bonjour"}],
        tools=[
            {
                "name": "get_financial_summary",
                "description": "Résumé",
                "input_schema": {"type": "object", "properties": {}},
            }
        ],
        max_tokens=256,
    )

    assert reply == {
        "stop_reason": "end_turn",
        "content": [{"type": "text", "text": "Bonjour, je peux aider."}],
    }
    assert captured["systemInstruction"] == {"parts": [{"text": "Tu es Floussi."}]}
    assert captured["contents"] == [{"role": "user", "parts": [{"text": "Bonjour"}]}]
    assert captured["generationConfig"]["maxOutputTokens"] == 256
    assert captured["generationConfig"]["thinkingConfig"] == {"thinkingBudget": 0}
    declaration = captured["tools"][0]["functionDeclarations"][0]
    assert declaration["name"] == "get_financial_summary"
    assert declaration["parameters"]["type"] == "OBJECT"


def test_gemini_create_message_maps_function_calls(monkeypatch):
    client = GeminiClient("cle-test", "gemini-test")
    monkeypatch.setattr(
        client,
        "_post",
        lambda payload: {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {"text": "Je regarde."},
                            {
                                "functionCall": {
                                    "name": "simulate_transaction",
                                    "args": {"montant": "800"},
                                }
                            },
                        ]
                    }
                }
            ]
        },
    )
    reply = client.create_message(system="s", messages=[], tools=[], max_tokens=100)
    assert reply["stop_reason"] == "tool_use"
    text_block, call_block = reply["content"]
    assert text_block == {"type": "text", "text": "Je regarde."}
    assert call_block["type"] == "tool_use"
    assert call_block["name"] == "simulate_transaction"
    assert call_block["input"] == {"montant": "800"}
    assert call_block["id"].startswith("call_")


def test_gemini_preserves_thought_signature_for_function_calls(monkeypatch):
    client = GeminiClient("cle-test", "gemini-test")
    monkeypatch.setattr(
        client,
        "_post",
        lambda payload: {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {
                                "functionCall": {"name": "get_budget_status", "args": {}},
                                "thoughtSignature": "sig-123",
                            }
                        ]
                    }
                }
            ]
        },
    )
    reply = client.create_message(system="s", messages=[], tools=[], max_tokens=100)
    call_block = reply["content"][0]
    assert call_block["thought_signature"] == "sig-123"

    # La signature doit être renvoyée à Gemini dans la conversation suivante.
    contents = llm_client._gemini_contents(
        [{"role": "assistant", "content": reply["content"]}]
    )
    assert contents[0]["parts"][0]["thoughtSignature"] == "sig-123"


@pytest.mark.parametrize(
    "response",
    [
        {"promptFeedback": {"blockReason": "SAFETY"}},
        {"candidates": []},
    ],
)
def test_gemini_create_message_reports_blocked_or_empty_answers(monkeypatch, response):
    client = GeminiClient("cle-test", "gemini-test")
    monkeypatch.setattr(client, "_post", lambda payload: response)
    with pytest.raises(LLMError):
        client.create_message(system="s", messages=[], tools=[], max_tokens=100)


def test_gemini_retries_without_thinking_config_when_model_rejects_it(monkeypatch):
    client = GeminiClient("cle-test", "gemini-ancien")
    payloads = []

    def fake_post(payload):
        payloads.append(json.loads(json.dumps(payload)))
        if len(payloads) == 1:
            raise LLMError("Le service IA a refusé la requête. Reformulez votre question.")
        return {"candidates": [{"content": {"parts": [{"text": "OK"}]}}]}

    monkeypatch.setattr(client, "_post", fake_post)
    reply = client.create_message(system="s", messages=[], tools=[], max_tokens=100)

    assert reply["content"][0]["text"] == "OK"
    assert "thinkingConfig" in payloads[0]["generationConfig"]
    assert "thinkingConfig" not in payloads[1]["generationConfig"]


def test_read_json_retries_once_on_temporary_server_error(monkeypatch):
    calls = []

    def fake_urlopen(*args, **kwargs):
        calls.append(1)
        if len(calls) == 1:
            raise error.HTTPError("https://example.test", 503, "Unavailable", None, None)
        return FakeResponse({"candidates": []})

    monkeypatch.setattr(llm_client.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(llm_client.time, "sleep", lambda seconds: None)

    assert llm_client._read_json(_request("https://example.test"), 5.0) == {"candidates": []}
    assert len(calls) == 2


class FakeResponse:
    def __init__(self, payload=None):
        self._payload = payload
        self._body = json.dumps(payload).encode("utf-8") if payload is not None else b"pas du json"

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self._body


def test_gemini_transcription_sends_inline_audio(monkeypatch):
    client = GeminiClient("cle-test", "gemini-test")
    captured = {}

    def fake_post(payload):
        captured.update(payload)
        return {"candidates": [{"content": {"parts": [{"text": "  Bonjour Floussi  "}]}}]}

    monkeypatch.setattr(client, "_post", fake_post)
    audio = b"RIFF-fake-audio"
    assert client.transcribe_audio(audio, mime_type="audio/wav") == "Bonjour Floussi"

    parts = captured["contents"][0]["parts"]
    assert parts[0]["text"].startswith("Transcris")
    inline = parts[1]["inlineData"]
    assert inline["mimeType"] == "audio/wav"
    assert base64.b64decode(inline["data"]) == audio
    assert captured["generationConfig"]["temperature"] == 0.0


def test_gemini_transcription_rejects_empty_and_oversized_audio():
    client = GeminiClient("cle-test", "gemini-test")
    with pytest.raises(LLMError):
        client.transcribe_audio(b"")
    with pytest.raises(LLMError):
        client.transcribe_audio(b"x" * (llm_client.MAX_AUDIO_BYTES + 1))


def test_gemini_transcription_requires_detected_speech(monkeypatch):
    client = GeminiClient("cle-test", "gemini-test")
    monkeypatch.setattr(client, "_post", lambda payload: {"candidates": []})
    with pytest.raises(LLMError):
        client.transcribe_audio(b"audio")

    monkeypatch.setattr(
        client,
        "_post",
        lambda payload: {"candidates": [{"content": {"parts": [{"text": "   "}]}}]},
    )
    with pytest.raises(LLMError):
        client.transcribe_audio(b"audio")


def _request(url: str) -> request.Request:
    return request.Request(url, data=b"{}", method="POST")


def test_read_json_maps_gemini_http_errors(monkeypatch):
    def raise_401(*args, **kwargs):
        raise error.HTTPError(
            llm_client.GEMINI_API_URL, 401, "Unauthorized", None, None
        )

    monkeypatch.setattr(llm_client.request, "urlopen", raise_401)
    with pytest.raises(LLMError) as info:
        llm_client._read_json(_request(f"{llm_client.GEMINI_API_URL}/x:generateContent"), 5.0)
    assert "GEMINI_API_KEY" in str(info.value)


def test_read_json_maps_network_and_invalid_json_errors(monkeypatch):
    def raise_url_error(*args, **kwargs):
        raise error.URLError("hors ligne")

    monkeypatch.setattr(llm_client.request, "urlopen", raise_url_error)
    with pytest.raises(LLMError) as info:
        llm_client._read_json(_request("https://example.test"), 5.0)
    assert "Connexion" in str(info.value)

    class FakeResponse:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return b"pas du json"

    monkeypatch.setattr(llm_client.request, "urlopen", lambda *args, **kwargs: FakeResponse())
    with pytest.raises(LLMError) as info:
        llm_client._read_json(_request("https://example.test"), 5.0)
    assert "inattendue" in str(info.value)
