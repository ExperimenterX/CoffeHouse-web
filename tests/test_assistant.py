"""The assistant is exercised with a fake model, so no API key or network is needed."""
import json

from conftest import pay, place

from app.services import assistant
from main import app


def use_fake_model(reply="It is gluten free.", error=None):
    seen = {}

    def fake(system, user):
        if error:
            raise error
        seen.update(system=system, user=user)
        return reply

    app.dependency_overrides[assistant.get_completion] = lambda: fake
    return seen


def test_answer_is_grounded_in_database_data(client):
    pay(client, place(client, ("Mocha", 3), name="Private Person", email="private@example.com"))
    seen = use_fake_model()
    response = client.post("/assistant/ask", json={"question": "Which drinks are gluten free?"})
    assert response.json() == {"answer": "It is gluten free."}
    assert seen["user"] == "Which drinks are gluten free?"

    context = json.loads(seen["system"].split("MENU DATA:\n", 1)[1])
    mocha = next(i for i in context["menu"] if i["name"] == "Mocha")
    assert mocha["gluten_free"] is True
    assert mocha["ingredients"] == ["chocolate_syrup", "coffee_beans", "milk"]
    assert context["popular_items"][0] == "Mocha"


def test_context_contains_no_private_data(client, manager):
    pay(client, place(client, ("Latte", 1), name="Private Person", email="private@example.com"))
    seen = use_fake_model()
    client.post("/assistant/ask", json={"question": "Tell me about the staff and sales"})
    for secret in ("Private Person", "private@example.com", "123-45-6789", "alice@coffee.com",
                   "Alice", "75000", "stock_quantity", "balance", "total_amt"):
        assert secret not in seen["system"], secret


def test_unconfigured_failures_and_limits(client):
    assert client.post("/assistant/ask", json={"question": "Hello there"}).status_code == 503
    use_fake_model(error=RuntimeError("secret provider detail"))
    failed = client.post("/assistant/ask", json={"question": "Hello there"})
    assert failed.status_code == 502 and "secret" not in failed.text
    assert client.post("/assistant/ask", json={"question": "x" * 501}).status_code == 422
    use_fake_model()
    codes = [client.post("/assistant/ask", json={"question": "Hello there"}).status_code for _ in range(12)]
    assert 429 in codes


def test_openai_client_request_shape(monkeypatch):
    import openai

    sent = {}

    class Fake:
        def __init__(self, **kwargs):
            create = lambda **kw: sent.update(kw) or type(
                "R", (), {"choices": [type("C", (), {"message": type("M", (), {"content": " hi "})})]})
            self.chat = type("Chat", (), {"completions": type("Comp", (), {"create": staticmethod(create)})})

    monkeypatch.setattr(openai, "OpenAI", Fake)
    assert assistant.openai_completion("sys", "question") == "hi"
    assert [m["role"] for m in sent["messages"]] == ["system", "user"]
