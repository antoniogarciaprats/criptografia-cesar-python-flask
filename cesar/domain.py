"""Cifrado César independiente de Flask y de cualquier entrada/salida."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Alphabet:
    """Alfabeto ordenado con correspondencia uno a uno entre ambas cajas."""

    upper: str

    def __post_init__(self) -> None:
        if not isinstance(self.upper, str):
            raise TypeError("El alfabeto debe ser una cadena.")
        lower = self.upper.lower()
        if (
            len(self.upper) < 2
            or not self.upper.isalpha()
            or not self.upper.isupper()
            or len(set(self.upper)) != len(self.upper)
            or any(len(char.lower()) != 1 for char in self.upper)
            or len(set(lower)) != len(self.upper)
            or set(self.upper) & set(lower)
        ):
            raise ValueError("Usa letras mayúsculas únicas con minúsculas unívocas.")

    @property
    def size(self) -> int:
        return len(self.upper)

    def rotated(self, shift: int) -> str:
        """Rota circularmente el alfabeto; admite desplazamientos negativos."""
        offset = shift % self.size
        return self.upper[offset:] + self.upper[:offset]


LATIN = Alphabet("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
SPANISH = Alphabet("ABCDEFGHIJKLMNÑOPQRSTUVWXYZ")
ALPHABETS = {"latin": LATIN, "spanish": SPANISH}


@dataclass(frozen=True, slots=True)
class CaesarCipher:
    """Sustitución por desplazamiento; uso exclusivamente educativo."""

    shift: int = 3
    alphabet: Alphabet = SPANISH

    def __post_init__(self) -> None:
        # bool hereda de int, pero True y False no son claves de esta API.
        if type(self.shift) is not int:
            raise TypeError("El desplazamiento debe ser un entero.")
        if not isinstance(self.alphabet, Alphabet):
            raise TypeError("Debes proporcionar un objeto Alphabet.")

    @property
    def effective_shift(self) -> int:
        return self.shift % self.alphabet.size

    def encrypt(self, text: str) -> str:
        """Cifra conservando caja y caracteres ajenos al alfabeto."""
        return self._transform(text, self.effective_shift)

    def decrypt(self, text: str) -> str:
        """Descifra con el mismo alfabeto y la misma clave de cifrado."""
        return self._transform(text, -self.effective_shift)

    def _transform(self, text: str, shift: int) -> str:
        if not isinstance(text, str):
            raise TypeError("El texto debe ser una cadena.")
        source = self.alphabet.upper
        target = self.alphabet.rotated(shift)
        table = str.maketrans(source + source.lower(), target + target.lower())
        return text.translate(table)
