"""Reglas de negocio de VotoEPIS compartidas por varios módulos (Lab 12, HU-08 · T2).

Existe para que cada regla viva en UN solo lugar. Antes, la lista de votos no válidos era una
tupla local dentro de ServicioVotacion.computar_votos_validos (Issue 02); HU-08 la necesita también.
"""
from __future__ import annotations

# Issue 02: los votos en blanco y nulos se cuentan como emitidos, pero no son válidos
# y no se transfieren a ningún candidato o lista.
ETIQUETAS_NO_VALIDAS = frozenset({"voto en blanco", "voto nulo", "blanco", "nulo"})


def es_voto_valido(etiqueta: str) -> bool:
    """True si la opción cuenta como voto válido (no es blanco ni nulo, sin importar mayúsculas)."""
    return etiqueta.strip().lower() not in ETIQUETAS_NO_VALIDAS
