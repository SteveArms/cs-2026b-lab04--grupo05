"""Borrador didáctico de HU-08. No usar en la publicación de resultados."""

from dataclasses import dataclass

import pandas_votos_helper  # noqa: F401


@dataclass(frozen=True)
class ResultadoMesa:
    mesa: str
    emitidos: int
    votos: dict[str, int]
    validos: int
    porcentajes: dict[str, float]


def normalizar_codigo(codigo):
    if isinstance(codigo, int):
        return f"M-{codigo:02d}"
    return codigo.upper()


def resultados_por_mesa(eleccion, urnas):
    if not urnas or not eleccion.opciones:
        return []
    etiquetas = {opcion.id: opcion.etiqueta for opcion in eleccion.opciones}
    resultados = []
    for codigo, urna in sorted(urnas.items()):
        if urna is None:
            continue
        votos = dict.fromkeys(etiquetas.values(), 0)
        for papeleta in urna:
            etiqueta = etiquetas.get(papeleta.opcion_id, "Opción desconocida")
            votos[etiqueta] = votos.get(etiqueta, 0) + 1
        validos = {nombre: n for nombre, n in votos.items() if nombre not in {"Voto en Blanco", "Voto Nulo"}}
        total = sum(validos.values())
        porcentajes = {nombre: round(n * 100 / total, 2) for nombre, n in validos.items()}
        resultados.append(ResultadoMesa(normalizar_codigo(codigo), len(urna), votos, total, porcentajes))
    return resultados
