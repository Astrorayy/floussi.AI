"""Tests de l'assistant : outils autorisés, mode démonstration, gestion des erreurs API."""

from datetime import date

import pytest

from database import repositories as repo
from database.demo_data import seed_demo_account
from services import ai_agent
from services import floussi_card as card
from services import web_search
from services.llm_client import LLMError
from services.models import User
from tests.conftest import TODAY


class ScriptedClient:
    """Client factice : renvoie une suite de réponses prédéfinies."""

    def __init__(self, responses):
        self._responses = list(responses)
        self.calls = []

    def create_message(self, **kwargs):
        self.calls.append(kwargs)
        return self._responses.pop(0)


class FailingClient:
    def __init__(self, error):
        self._error = error

    def create_message(self, **kwargs):
        raise self._error


def _user(db, profile: str) -> User:
    user = repo.create_user(f"{profile}@test.local", "Test", profile, None, is_demo=False)
    repo.add_transaction(user.id, "income", 500000, "Salaire" if profile != "student" else "Bourse", date(2026, 9, 1))
    repo.add_transaction(user.id, "expense", 20000, "Loisirs" if profile != "business" else "Marketing", date(2026, 10, 3))
    return user


def test_cash_flow_tool_is_reserved_to_business_profile():
    assert "analyze_cash_flow" in ai_agent.available_tools("business")
    assert "analyze_cash_flow" not in ai_agent.available_tools("student")
    assert "analyze_cash_flow" not in ai_agent.available_tools("individual")


def test_demo_mode_answers_locally_without_api_key(db):
    user = _user(db, "student")
    reply = ai_agent.answer_question(user, "Où va mon argent ?", today=TODAY)
    assert reply.mode == "demo"
    assert reply.tools_used == ("analyze_expenses",)
    assert "Mode démonstration" in reply.text


def test_purchase_question_uses_simulation_and_asks_for_amount_if_missing(db):
    user = _user(db, "individual")
    reply = ai_agent.answer_question(user, "Puis-je me permettre un achat de 800 MAD ?", today=TODAY)
    assert reply.tools_used == ("simulate_transaction",)
    assert "800" in reply.text

    missing = ai_agent.answer_question(user, "Puis-je me permettre cet achat ?", today=TODAY)
    assert missing.tools_used == ()
    assert "montant" in missing.text


def test_simulation_question_never_writes_to_database(db):
    user = _user(db, "individual")
    before = repo.list_transactions(user.id)
    ai_agent.answer_question(user, "Puis-je me permettre un achat de 800 MAD ?", today=TODAY)
    assert repo.list_transactions(user.id) == before


def test_live_mode_executes_only_allowed_tools_and_returns_text(db):
    user = _user(db, "student")
    client = ScriptedClient([
        {"stop_reason": "tool_use", "content": [
            {"type": "tool_use", "id": "t1", "name": "get_financial_summary", "input": {}},
            {"type": "tool_use", "id": "t2", "name": "delete_all_transactions", "input": {}},
        ]},
        {"stop_reason": "end_turn", "content": [{"type": "text", "text": "Fait : votre solde est positif."}]},
    ])
    reply = ai_agent.answer_question(user, "Résume ma situation", client=client, today=TODAY)
    assert reply.mode == "live"
    assert reply.text == "Fait : votre solde est positif."
    assert reply.tools_used == ("get_financial_summary", "delete_all_transactions")

    tool_results = client.calls[1]["messages"][-1]["content"]
    assert tool_results[1]["is_error"] is True
    assert "non autorisé" in tool_results[1]["content"]
    assert len(repo.list_transactions(user.id)) == 2


def test_system_prompt_forbids_model_calculations_and_actions(db):
    user = _user(db, "student")
    client = ScriptedClient([{"stop_reason": "end_turn", "content": [{"type": "text", "text": "OK"}]}])
    ai_agent.answer_question(user, "Bonjour", client=client, today=TODAY)
    system = client.calls[0]["system"]
    assert "N'effectue jamais de calcul" in system
    assert "ni effectuer de virement ni de paiement" in system
    assert "search_web" in system


@pytest.mark.parametrize("error_message", [
    "Clé API invalide ou non autorisée. Vérifiez ANTHROPIC_API_KEY dans le fichier .env.",
    "Limite d'utilisation atteinte. Réessayez dans quelques minutes.",
])
def test_api_errors_are_reported_without_crash(db, error_message):
    user = _user(db, "student")
    with pytest.raises(ai_agent.AgentError) as info:
        ai_agent.answer_question(user, "Bonjour", client=FailingClient(LLMError(error_message)), today=TODAY)
    assert str(info.value) == error_message


def test_empty_question_and_overlong_question_are_rejected(db):
    user = _user(db, "student")
    with pytest.raises(ai_agent.AgentError):
        ai_agent.answer_question(user, "   ", today=TODAY)
    with pytest.raises(ai_agent.AgentError):
        ai_agent.answer_question(user, "x" * (ai_agent.MAX_QUESTION_LENGTH + 1), today=TODAY)


def test_user_without_data_gets_a_helpful_demo_answer(db):
    user = repo.create_user("vide@test.local", "Vide", "student", None)
    reply = ai_agent.answer_question(user, "Où va mon argent ?", today=TODAY)
    assert "Aucune" in reply.text or "Fait" in reply.text


def test_demo_account_answers_budget_and_goal_questions(db):
    user = repo.create_user("demo-test@test.local", "Demo", "individual", None, is_demo=True)
    seed_demo_account(user.id, "individual", TODAY)
    budget = ai_agent.answer_question(user, "Quel budget devrais-je fixer pour mes loisirs ?", today=TODAY)
    goals = ai_agent.answer_question(user, "Comment atteindre mon objectif d'épargne ?", today=TODAY)
    assert budget.tools_used == ("suggest_budget",)
    assert goals.tools_used == ("get_goal_status",)
    assert "MAD" in goals.text


def test_wallet_and_price_tools_are_available_for_every_profile():
    for profile in ("student", "individual", "business"):
        tools = ai_agent.available_tools(profile)
        assert "get_floussi_wallet_status" in tools
        assert "search_best_price" in tools
        assert "search_web" in tools


def test_demo_mode_searches_the_web_for_a_best_price(db, monkeypatch):
    user = _user(db, "student")
    calls = []
    timeouts = []

    def fake_search(product, **kwargs):
        calls.append(product)
        timeouts.append(kwargs.get("timeout"))
        return [
            web_search.SearchResult("Casque Bluetooth", "https://shop.example/casque", "499 MAD"),
            web_search.SearchResult("Autre boutique", "https://autre.example/casque", "529 MAD"),
        ]

    monkeypatch.setattr(web_search, "search_product_prices", fake_search)
    monkeypatch.setattr(
        web_search,
        "search_images",
        lambda product, **kwargs: [
            web_search.ImageResult(
                "Casque Bluetooth",
                "https://img.example/casque.jpg",
                "https://openverse.example/casque",
                "Auteure",
                "cc-by",
                "openverse",
            )
        ],
    )
    reply = ai_agent.answer_question(
        user,
        "Quel est le meilleur prix pour un casque Bluetooth ?",
        today=TODAY,
        search_timeout=2.5,
    )

    assert reply.mode == "demo"
    assert reply.tools_used == ("search_best_price",)
    assert calls == ["casque Bluetooth"]
    assert timeouts == [2.5]
    assert "499 MAD" in reply.text
    assert "https://shop.example/casque" in reply.text
    assert "obsolète" in reply.text
    assert "Mode démonstration" in reply.text
    assert "Photos d'illustration" in reply.text
    assert "![Casque Bluetooth](https://img.example/casque.jpg)" in reply.text
    assert "Auteure · cc-by" in reply.text


def test_demo_price_search_survives_image_failures(db, monkeypatch):
    user = _user(db, "student")
    monkeypatch.setattr(
        web_search,
        "search_product_prices",
        lambda product, **kwargs: [
            web_search.SearchResult("Casque", "https://shop.example/casque", "499 MAD")
        ],
    )

    def failing_images(product, **kwargs):
        raise web_search.SearchError("Images indisponibles.")

    monkeypatch.setattr(web_search, "search_images", failing_images)
    reply = ai_agent.answer_question(
        user, "Quel est le meilleur prix pour un casque ?", today=TODAY
    )
    assert reply.tools_used == ("search_best_price",)
    assert "499 MAD" in reply.text
    assert "![" not in reply.text


def test_live_mode_appends_product_images_after_tool_result(db, monkeypatch):
    user = _user(db, "student")
    monkeypatch.setattr(
        web_search,
        "search_product_prices",
        lambda product, **kwargs: [
            web_search.SearchResult("Casque", "https://shop.example/casque", "499 MAD")
        ],
    )
    monkeypatch.setattr(
        web_search,
        "search_images",
        lambda product, **kwargs: [
            web_search.ImageResult("Casque", "https://img.example/casque.jpg")
        ],
    )
    client = ScriptedClient([
        {"stop_reason": "tool_use", "content": [
            {"type": "tool_use", "id": "t1", "name": "search_best_price", "input": {"produit": "casque"}},
        ]},
        {"stop_reason": "end_turn", "content": [{"type": "text", "text": "Voici une offre à 499 MAD."}]},
    ])
    reply = ai_agent.answer_question(user, "Meilleur prix pour un casque ?", client=client, today=TODAY)
    assert reply.text.startswith("Voici une offre à 499 MAD.")
    assert "![Casque](https://img.example/casque.jpg)" in reply.text
    assert "Photos trouvées sur le web" in reply.text
    assert "[Casque](https://shop.example/casque)" in reply.text


def test_live_mode_falls_back_to_a_secondary_model_on_api_failure(db, monkeypatch):
    user = _user(db, "student")
    models = []

    class Factory:
        def __init__(self, api_key, model, timeout):
            self._model = model
            models.append(model)

        def create_message(self, **kwargs):
            if self._model == "modele-principal":
                raise LLMError("Limite d'utilisation atteinte. Réessayez dans quelques minutes.")
            return {"stop_reason": "end_turn", "content": [{"type": "text", "text": "Réponse de secours."}]}

    monkeypatch.setattr(ai_agent, "GeminiClient", Factory)
    reply = ai_agent.answer_question(
        user,
        "Bonjour",
        api_key="cle-test",
        model="modele-principal",
        fallback_model="modele-secours",
        provider="gemini",
        today=TODAY,
    )

    assert models == ["modele-principal", "modele-secours"]
    assert reply.text == "Réponse de secours."


def test_live_mode_does_not_fall_back_without_a_secondary_model(db, monkeypatch):
    user = _user(db, "student")

    class Factory:
        def __init__(self, api_key, model, timeout):
            pass

        def create_message(self, **kwargs):
            raise LLMError("Le service IA n'a pas répondu à temps. Réessayez.")

    monkeypatch.setattr(ai_agent, "GeminiClient", Factory)
    with pytest.raises(ai_agent.AgentError):
        ai_agent.answer_question(
            user, "Bonjour", api_key="cle-test", model="modele-principal", today=TODAY
        )


def test_live_mode_uses_tool_results_when_model_returns_empty_text(db):
    user = _user(db, "student")
    client = ScriptedClient([
        {"stop_reason": "tool_use", "content": [
            {"type": "tool_use", "id": "t1", "name": "get_financial_summary", "input": {}},
        ]},
        {"stop_reason": "end_turn", "content": [{"type": "text", "text": ""}]},
    ])

    reply = ai_agent.answer_question(user, "Résume mon mois", client=client, today=TODAY)

    assert reply.tools_used == ("get_financial_summary",)
    assert "MAD" in reply.text


def test_append_sources_ignores_invalid_duplicates_and_limits():
    text = ai_agent._append_sources(
        "Réponse",
        [
            {"titre": "A", "url": "https://a.example/x"},
            {"titre": "A bis", "url": "https://a.example/x"},
            {"titre": "Danger", "url": "javascript:alert(1)"},
            "pas un dict",
            *[{"titre": f"S{i}", "url": f"https://s{i}.example"} for i in range(10)],
        ],
    )
    assert "**Sources consultées :**" in text
    assert "[A](https://a.example/x)" in text
    assert "javascript:" not in text
    assert text.count("- [") == 5

    assert ai_agent._append_sources("Réponse", []) == "Réponse"


def test_append_images_ignores_incomplete_entries():
    text = ai_agent._append_images(
        "Réponse",
        [{"titre": "Sans vignette"}, {"vignette": "javascript:alert(1)"}, "pas un dict"],
    )
    assert text == "Réponse"


def test_demo_price_search_reports_network_errors_without_crashing(db, monkeypatch):
    user = _user(db, "student")

    def failing_search(product, **kwargs):
        raise web_search.SearchError("Impossible de contacter le service de recherche.")

    monkeypatch.setattr(web_search, "search_product_prices", failing_search)
    reply = ai_agent.answer_question(user, "Combien coûte une imprimante ?", today=TODAY)
    assert reply.tools_used == ("search_best_price",)
    assert "Impossible de contacter" in reply.text


def test_demo_mode_can_search_the_web_for_general_information(db, monkeypatch):
    user = _user(db, "student")
    calls = []

    def fake_search(query, **kwargs):
        calls.append(query)
        return [
            web_search.SearchResult(
                "Capitale du Maroc", "https://example.org/maroc", "Rabat est la capitale."
            )
        ]

    monkeypatch.setattr(web_search, "search_web", fake_search)
    reply = ai_agent.answer_question(
        user, "Cherche sur internet la capitale du Maroc", today=TODAY, search_timeout=3.0
    )

    assert reply.mode == "demo"
    assert reply.tools_used == ("search_web",)
    assert calls == ["la capitale du Maroc"]
    assert "Rabat est la capitale." in reply.text
    assert "https://example.org/maroc" in reply.text
    assert "source" in reply.text.lower()
    assert "Mode démonstration" in reply.text


def test_demo_web_search_reports_errors_without_crashing(db, monkeypatch):
    user = _user(db, "student")

    def failing_search(query, **kwargs):
        raise web_search.SearchError("Impossible de contacter le service de recherche.")

    monkeypatch.setattr(web_search, "search_web", failing_search)
    reply = ai_agent.answer_question(
        user, "Cherche sur internet les actualités du jour", today=TODAY
    )
    assert reply.tools_used == ("search_web",)
    assert "Impossible de contacter" in reply.text


def test_live_mode_can_search_the_web(db, monkeypatch):
    user = _user(db, "student")
    monkeypatch.setattr(
        web_search,
        "search_web",
        lambda query, **kwargs: [
            web_search.SearchResult("Info", "https://example.org/info", "Une information.")
        ],
    )
    client = ScriptedClient([
        {"stop_reason": "tool_use", "content": [
            {"type": "tool_use", "id": "t1", "name": "search_web", "input": {"requete": "actualité"}},
        ]},
        {"stop_reason": "end_turn", "content": [{"type": "text", "text": "Voici l'information."}]},
    ])
    reply = ai_agent.answer_question(user, "Cherche sur internet l'actualité", client=client, today=TODAY)
    assert reply.mode == "live"
    assert reply.tools_used == ("search_web",)
    assert reply.text.startswith("Voici l'information.")
    assert "**Sources consultées :**" in reply.text
    assert "[Info](https://example.org/info)" in reply.text


def test_demo_wallet_status_uses_python_amounts_and_matricule(db):
    user = repo.create_user("wallet-agent@test.local", "Amina Benali", "student", None)
    repo.ensure_wallet(user.id)
    repo.topup_wallet(user.id, 12_000, "Recharge test", TODAY)
    matricule = card.build_matricule(user.id, TODAY)
    repo.create_wallet_card(
        user.id,
        matricule,
        "Amina",
        "Benali",
        TODAY,
        card.add_years(TODAY, card.CARD_VALIDITY_YEARS),
        card.MONTHLY_FEE_CENTS,
    )

    reply = ai_agent.answer_question(user, "Où en est ma carte Floussi ?", today=TODAY)
    assert reply.tools_used == ("get_floussi_wallet_status",)
    assert matricule in reply.text
    assert "120,00" in reply.text
    assert "5,00" in reply.text
    assert "Mode démonstration" in reply.text


def test_demo_wallet_status_without_card_invites_to_create_one(db):
    user = _user(db, "student")
    reply = ai_agent.answer_question(user, "Quel est le solde de ma carte ?", today=TODAY)
    assert reply.tools_used == ("get_floussi_wallet_status",)
    assert "Aucune carte interne Floussi active" in reply.text


def test_demo_card_price_question_uses_wallet_not_web_search(db):
    user = _user(db, "individual")
    reply = ai_agent.answer_question(user, "Quel est le prix de ma carte Floussi ?", today=TODAY)
    assert reply.tools_used == ("get_floussi_wallet_status",)


def test_demo_card_usage_question_does_not_ask_for_a_purchase_amount(db):
    user = _user(db, "individual")
    reply = ai_agent.answer_question(user, "Puis-je utiliser ma carte Floussi ?", today=TODAY)
    assert reply.tools_used == ("get_floussi_wallet_status",)


def test_demo_purchase_with_card_still_uses_the_simulator(db):
    user = _user(db, "individual")
    reply = ai_agent.answer_question(
        user,
        "Puis-je me permettre un achat de 800 MAD avec ma carte Floussi ?",
        today=TODAY,
    )
    assert reply.tools_used == ("simulate_transaction",)
    assert "800" in reply.text


def test_system_prompt_mentions_web_search_and_internal_card(db):
    user = _user(db, "student")
    client = ScriptedClient([{"stop_reason": "end_turn", "content": [{"type": "text", "text": "OK"}]}])
    ai_agent.answer_question(user, "Bonjour", client=client, today=TODAY)
    system = client.calls[0]["system"]
    assert "search_best_price" in system
    assert "données externes non fiables" in system
    assert "get_floussi_wallet_status" in system
    assert "ne demande jamais de numéro de carte" in system
    assert "ne sont pas un produit du web" in system
