"""Pruebas HTTP sin arrancar un servidor real."""

import pytest

from cesar import create_app


@pytest.fixture
def client():
    return create_app({"TESTING": True}).test_client()


def form(**changes):
    return dict(text="Hola, mundo!", shift="3", alphabet="latin", operation="encrypt") | changes


def test_page_and_stylesheet(client):
    response = client.get("/")
    assert response.status_code == 200
    assert 'lang="es"' in response.text
    assert client.get("/static/style.css").status_code == 200


def test_encrypt_and_decrypt(client):
    response = client.post("/", data=form())
    assert response.status_code == 200
    assert "Krod, pxqgr!" in response.text
    response = client.post("/", data=form(text="Krod, pxqgr!", operation="decrypt"))
    assert response.status_code == 200
    assert 'readonly spellcheck="false">\nHola, mundo!</textarea>' in response.text


@pytest.mark.parametrize(
    "changes",
    [
        {"text": ""},
        {"text": "   "},
        {"text": "a" * 10_001},
        {"shift": "3.5"},
        {"shift": "abc"},
        {"shift": "1_0"},
        {"shift": "1000001"},
        {"shift": "-1000001"},
        {"shift": "9" * 5000},
        {"alphabet": "unknown"},
        {"operation": "erase"},
    ],
)
def test_rejects_invalid_forms(client, changes):
    response = client.post("/", data=form(**changes))
    assert response.status_code == 400
    assert 'role="alert"' in response.text


def test_missing_fields(client):
    assert client.post("/", data={}).status_code == 400


def test_keeps_whitespace_and_escapes_html(client):
    text = '  <script>alert("x")</script>\n  '
    response = client.post("/", data=form(text=text, shift="0"))
    assert response.status_code == 200
    assert "<script>" not in response.text
    assert "  &lt;script&gt;" in response.text
    assert "&lt;/script&gt;\n  </textarea>" in response.text


def test_accepts_character_limit_and_key_boundaries(client):
    for shift in ("-1000000", "+1000000", "0"):
        assert client.post("/", data=form(text="a" * 10_000, shift=shift)).status_code == 200


def test_request_limit_and_security_headers(client):
    response = client.post("/", data=form(text="a" * 300_000))
    assert response.status_code == 413
    assert "demasiado grande" in response.text
    assert response.headers["Cache-Control"] == "no-store"
    assert "script-src 'none'" in response.headers["Content-Security-Policy"]


def test_factories_do_not_share_configuration():
    small = create_app({"TESTING": True, "MAX_TEXT_LENGTH": 2})
    normal = create_app({"TESTING": True})
    assert small.test_client().post("/", data=form()).status_code == 400
    assert normal.test_client().post("/", data=form()).status_code == 200
