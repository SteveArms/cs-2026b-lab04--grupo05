"""HU-08 · Publicar resultados parciales por mesa (Lab 12).

Ver specs/hu-08/spec.md (criterios de aceptación) y specs/hu-08/plan.md (decisiones técnicas).
"""
from __future__ import annotations

import re

# Formato M-NN con dígitos ASCII: re.ASCII evita que \d acepte dígitos de otros alfabetos.
PATRON_CODIGO = re.compile(r"M-\d{2}", re.ASCII)


def normalizar_codigo(codigo: str) -> str:
    """'m-01', ' M-01 ' -> 'M-01'. Lanza ValueError si no tiene el formato M-NN."""
    normalizado = codigo.strip().upper()
    if not PATRON_CODIGO.fullmatch(normalizado):
        raise ValueError(f"Código de mesa inválido: {codigo!r} (formato esperado M-NN, por ejemplo M-01)")
    return normalizado
