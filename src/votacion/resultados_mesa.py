"""HU-08 · Publicar resultados parciales por mesa (Lab 12).

Ver specs/hu-08/spec.md (criterios de aceptación) y specs/hu-08/plan.md (decisiones técnicas).
"""
from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from votacion.estados import Eleccion
from votacion.reglas import es_voto_valido
from votacion.servicio import Papeleta

# Formato M-NN con dígitos ASCII: re.ASCII evita que \d acepte dígitos de otros alfabetos.
PATRON_CODIGO = re.compile(r"M-\d{2}", re.ASCII)


def normalizar_codigo(codigo: str) -> str:
    """'m-01', ' M-01 ' -> 'M-01'. Lanza ValueError si no tiene el formato M-NN."""
    normalizado = codigo.strip().upper()
    if not PATRON_CODIGO.fullmatch(normalizado):
        raise ValueError(f"Código de mesa inválido: {codigo!r} (formato esperado M-NN, por ejemplo M-01)")
    return normalizado


@dataclass(frozen=True)
class ResultadoMesa:
    """Resultado publicable de una mesa. ADR-002: solo cifras agregadas, ningún dato del votante."""

    mesa: str
    emitidos: int
    votos: dict[str, int]
    validos: int
    porcentajes: dict[str, float]


def resultados_por_mesa(eleccion: Eleccion, urnas: Mapping[str, Iterable[Papeleta]]) -> list[ResultadoMesa]:
    """Resultados de cada mesa, ordenados por código. Las urnas con el mismo código se suman."""
    agrupadas = _agrupar_por_codigo(urnas)
    return [_contar_mesa(eleccion, codigo, agrupadas[codigo]) for codigo in sorted(agrupadas)]


def _agrupar_por_codigo(urnas: Mapping[str, Iterable[Papeleta]]) -> dict[str, list[Papeleta]]:
    agrupadas: dict[str, list[Papeleta]] = {}
    for codigo, urna in urnas.items():
        agrupadas.setdefault(normalizar_codigo(codigo), []).extend(urna)
    return agrupadas


def _contar_mesa(eleccion: Eleccion, codigo: str, urna: list[Papeleta]) -> ResultadoMesa:
    votos = {o.etiqueta: 0 for o in eleccion.opciones}
    etiqueta_de = {o.id: o.etiqueta for o in eleccion.opciones}
    for papeleta in urna:
        votos[etiqueta_de[papeleta.opcion_id]] += 1
    validos = sum(n for etiqueta, n in votos.items() if es_voto_valido(etiqueta))
    porcentajes = {etiqueta: _porcentaje(n, validos) for etiqueta, n in votos.items() if es_voto_valido(etiqueta)}
    return ResultadoMesa(codigo, len(urna), votos, validos, porcentajes)


def _porcentaje(parte: int, total: int) -> float:
    return round(parte * 100 / total, 2) if total else 0.0
