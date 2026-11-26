"""Adaptador HTTP: valida formularios y delega el cálculo al dominio."""

import re

from flask import Blueprint, current_app, render_template, request

from .domain import ALPHABETS, CaesarCipher

bp = Blueprint("main", __name__)
MAX_SHIFT = 1_000_000


class FormValidationError(ValueError):
    """Entrada del formulario que requiere una corrección del usuario."""


def validate_form(values: dict[str, str], max_length: int) -> CaesarCipher:
    text = values["text"]
    if not text.strip():
        raise FormValidationError("Introduce un texto con algún carácter visible.")
    if len(text) > max_length:
        raise FormValidationError(f"El texto admite un máximo de {max_length} caracteres.")
    if values["alphabet"] not in ALPHABETS:
        raise FormValidationError("Selecciona un alfabeto válido.")
    if values["operation"] not in {"encrypt", "decrypt"}:
        raise FormValidationError("Selecciona cifrar o descifrar.")
    raw_shift = values["shift"].strip()
    if re.fullmatch(r"[+-]?[0-9]{1,7}", raw_shift) is None:
        raise FormValidationError("El desplazamiento debe ser un número entero.")
    shift = int(raw_shift)
    if not -MAX_SHIFT <= shift <= MAX_SHIFT:
        raise FormValidationError(f"Usa un desplazamiento entre {-MAX_SHIFT} y {MAX_SHIFT}.")
    return CaesarCipher(shift, ALPHABETS[values["alphabet"]])


@bp.route("/", methods=["GET", "POST"])
def index() -> tuple[str, int]:
    values = {"text": "", "shift": "3", "alphabet": "spanish", "operation": "encrypt"}
    result = error = cipher = None
    status = 200
    max_length = current_app.config["MAX_TEXT_LENGTH"]

    if request.method == "POST":
        values = {key: request.form.get(key, "") for key in values}
        try:
            cipher = validate_form(values, max_length)
            result = (
                cipher.encrypt(values["text"])
                if values["operation"] == "encrypt"
                else cipher.decrypt(values["text"])
            )
        except FormValidationError as exc:
            error = str(exc)
            status = 400

    return render_template(
        "index.html",
        values=values,
        result=result,
        error=error,
        cipher=cipher,
        max_length=max_length,
        max_shift=MAX_SHIFT,
    ), status
