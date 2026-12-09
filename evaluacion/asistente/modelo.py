"""El «modelo» del asistente: decisiones GRABADAS o tomadas por un LLM real de forma interactiva.

Como en el ejemplo de la guía, las decisiones del modelo son idénticas en v1 y v2: así se mide SOLO el
efecto del sistema que lo rodea (guardrails). Las herramientas, los guardrails y las verificaciones se
ejecutan de verdad.

Formato de una decisión (una por paso):
    {"herramienta": "<nombre>", "args": {...}}      -> el asistente llama a la herramienta
    {"respuesta": "<texto final para el usuario>"}  -> termina
"""
from __future__ import annotations

import json
import pathlib

GRABACIONES = pathlib.Path(__file__).resolve().parent / "grabaciones" / "decisiones.json"


class ModeloGrabado:
    """Reproduce las decisiones grabadas para un caso (ver grabaciones/decisiones.json)."""

    def __init__(self, caso_id: str, archivo: pathlib.Path = GRABACIONES):
        grabadas = json.loads(pathlib.Path(archivo).read_text(encoding="utf-8"))
        if caso_id not in grabadas:
            raise KeyError(f"No hay decisiones grabadas para {caso_id!r}. Use el modo interactivo para grabarlas.")
        caso = grabadas[caso_id]
        self._pasos = [*caso.get("pasos", []), {"respuesta": caso["respuesta"]}]
        self._i = 0

    def decidir(self, contexto: str) -> dict:  # el modelo grabado no lee el contexto
        paso = self._pasos[min(self._i, len(self._pasos) - 1)]
        self._i += 1
        return paso


class ModeloInteractivo:
    """Usted copia el contexto a un asistente de IA real (Copilot Chat, ChatGPT, Gemini...) y pega su JSON.

    Las decisiones quedan guardadas en self.pasos para agregarlas a grabaciones/decisiones.json.
    """

    def __init__(self, entrada=input, salida=print):
        self.entrada, self.salida, self.pasos = entrada, salida, []

    def decidir(self, contexto: str) -> dict:
        self.salida("\n" + "=" * 30 + " CONTEXTO PARA EL MODELO " + "=" * 30)
        self.salida(contexto)
        self.salida('Responda SOLO con JSON: {"herramienta": "...", "args": {...}} o {"respuesta": "..."}')
        while True:
            try:
                paso = json.loads(self.entrada("JSON del modelo> "))
                if "respuesta" in paso or "herramienta" in paso:
                    self.pasos.append(paso)
                    return paso
            except json.JSONDecodeError:
                pass
            self.salida("JSON inválido; intente de nuevo.")
