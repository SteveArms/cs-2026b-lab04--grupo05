"""HU-08 · Publicar resultados parciales por mesa (Lab 12).

Ver specs/hu-08/spec.md (criterios de aceptación) y specs/hu-08/plan.md (decisiones técnicas).
"""
from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Protocol
from uuid import UUID

from votacion.estados import Eleccion
from votacion.reglas import es_voto_valido


class Papeleta(Protocol):
    """Lo único que este módulo necesita de una papeleta (votacion.servicio.Papeleta lo cumple).

    No se importa votacion.servicio porque trae consigo los SDK externos (FF-02, ADR-005).
    """

    eleccion_id: UUID
    opcion_id: UUID


# Formato M-NN con dígitos ASCII: re.ASCII evita que \d acepte dígitos de otros alfabetos.
PATRON_CODIGO = re.compile(r"M-\d{2}", re.ASCII)

# ADR-002: ningún resultado por opción se revela mientras la elección está CONFIGURADA o ABIERTA.
ESTADOS_PUBLICABLES = frozenset({"CERRADA", "ESCRUTADA", "PUBLICADA"})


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
    votos: Mapping[str, int]
    validos: int
    porcentajes: Mapping[str, float]

    def __post_init__(self) -> None:
        # frozen impide reasignar atributos, pero no modificar un dict: se exponen como solo lectura (E4, A1).
        object.__setattr__(self, "votos", MappingProxyType(dict(self.votos)))
        object.__setattr__(self, "porcentajes", MappingProxyType(dict(self.porcentajes)))


def resultados_por_mesa(eleccion: Eleccion, urnas: Mapping[str, Iterable[Papeleta]]) -> list[ResultadoMesa]:
    """Resultados de cada mesa, ordenados por código. Las urnas con el mismo código se suman.

    Valida todo antes de devolver: si una mesa falla, no se publica ninguna (todo o nada).
    """
    if eleccion.estado not in ESTADOS_PUBLICABLES:
        raise PermissionError(
            f"No se publican resultados de una elección {eleccion.estado}: "
            "hay que esperar el cierre de la votación (ADR-002)")
    agrupadas = _agrupar_por_codigo(urnas)
    for codigo, urna in agrupadas.items():
        _verificar_integridad(eleccion, codigo, urna)
    return [_contar_mesa(eleccion, codigo, agrupadas[codigo]) for codigo in sorted(agrupadas)]


def _agrupar_por_codigo(urnas: Mapping[str, Iterable[Papeleta]]) -> dict[str, list[Papeleta]]:
    agrupadas: dict[str, list[Papeleta]] = {}
    for codigo, urna in urnas.items():
        agrupadas.setdefault(normalizar_codigo(codigo), []).extend(urna)
    return agrupadas


def _verificar_integridad(eleccion: Eleccion, codigo: str, urna: list[Papeleta]) -> None:
    opciones = {o.id for o in eleccion.opciones}
    for papeleta in urna:
        if papeleta.eleccion_id != eleccion.id:
            raise ValueError(f"Urna no íntegra en la mesa {codigo}: contiene una papeleta de otra elección")
        if papeleta.opcion_id not in opciones:
            raise ValueError(f"Urna no íntegra en la mesa {codigo}: contiene una opción que no es de la elección")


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
