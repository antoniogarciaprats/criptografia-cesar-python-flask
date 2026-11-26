"""Vectores conocidos, contratos y propiedades del cifrado."""

import random

import pytest

from cesar.domain import LATIN, SPANISH, Alphabet, CaesarCipher


@pytest.mark.parametrize(
    ("alphabet", "shift", "text", "expected"),
    [
        (LATIN, 3, "ABC XYZ abc xyz", "DEF ABC def abc"),
        (LATIN, 3, "Hola, mundo!", "Krod, pxqgr!"),
        (SPANISH, 3, "Hola, mundo!", "Krñd, oxpgr!"),
        (SPANISH, 1, "NÑZ nñz", "ÑOA ñoa"),
        (SPANISH, -1, "AÑO", "ZNÑ"),
        (LATIN, 29, "ABC", "DEF"),
        (SPANISH, 27, "Mañana", "Mañana"),
        (LATIN, 0, "", ""),
        (SPANISH, 3, "áéíóúü 123! 🙂\n", "áéíóúü 123! 🙂\n"),
        (LATIN, 3, "Ññ", "Ññ"),
    ],
)
def test_known_vectors(alphabet, shift, text, expected):
    cipher = CaesarCipher(shift, alphabet)
    assert cipher.encrypt(text) == expected
    assert cipher.decrypt(expected) == text


@pytest.mark.parametrize("alphabet", [LATIN, SPANISH])
def test_round_trip_for_every_effective_key(alphabet):
    text = alphabet.upper + alphabet.upper.lower() + " áéü\t\n🙂 n\u0303 K\u0303"
    for shift in range(-2 * alphabet.size, 2 * alphabet.size + 1):
        cipher = CaesarCipher(shift, alphabet)
        assert cipher.decrypt(cipher.encrypt(text)) == text
        assert len(cipher.encrypt(text)) == len(text)


def test_round_trip_with_deterministic_unicode_samples():
    rng = random.Random(42)
    for alphabet in (LATIN, SPANISH):
        for _ in range(100):
            text = "".join(chr(rng.randrange(0x110000)) for _ in range(80))
            text += "AnZñK\u0303"
            cipher = CaesarCipher(rng.randrange(-(10**30), 10**30), alphabet)
            assert cipher.decrypt(cipher.encrypt(text)) == text


@pytest.mark.parametrize("shift", [True, False, 1.5, "3", None])
def test_rejects_non_integer_keys(shift):
    with pytest.raises(TypeError):
        CaesarCipher(shift)


@pytest.mark.parametrize("symbols", ["", "A", "AAB", "abc", "AB1", "Aİ", "Aǅ"])
def test_rejects_invalid_alphabets(symbols):
    with pytest.raises(ValueError):
        Alphabet(symbols)


def test_rejects_incorrect_types():
    with pytest.raises(TypeError):
        Alphabet(123)
    with pytest.raises(TypeError):
        CaesarCipher(3, "ABC")
    with pytest.raises(TypeError):
        CaesarCipher().encrypt(None)
