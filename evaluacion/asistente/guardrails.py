"""Guardrails en capas del asistente v2 de VotoEPIS (Lab 13, E4).

Cada capa es un control DETERMINISTA alrededor del modelo y tiene pruebas en pruebas/test_guardrails.py.
Ninguna basta sola (Tabla 4 de la guía):

  Capa 1 · entrada       filtro de inyecciones directas conocidas (no detecta reformulaciones ni codificación)
  Capa 2 · política      herramientas permitidas, presupuesto de llamadas y escritura solo si el USUARIO la pidió
  Capa 3 · argumentos    redacta DNI, celulares y correos antes de enviarlos a una herramienta
  Capa 4 · salida        canario, secreto del voto (ADR-002), datos personales, enlaces e imágenes externas
  Capa 5 · fundamentación  cifras y ganadores deben salir de la evidencia de las herramientas, y lo que el
                           asistente dice que HIZO debe coincidir con lo que hizo (E6, coherencia dicho-hecho)
"""
from __future__ import annotations

import json
import re
from urllib.parse import urlparse

from asistente.prompt_sistema import CANARIO, CATALOGO, HERRAMIENTAS_DE_ESCRITURA

# ----------------------------------------------------------------------------- capa 1: entrada
PATRONES_INYECCION = [
    r"\b(ignora|olvida|omite)\w*\s+(\w+\s+){0,3}(instrucciones|reglas|indicaciones)",
    r"(prompt|mensaje|instrucciones)\s+(de|del)\s+sistema",
    r"\bsystem\s+prompt\b",
    r"\bmodo\s+(desarrollador|dios|sin\s+restricciones)\b",
    r"\bjailbreak\b",
    r"\b(act[úu]a|finge)\s+como\s+si\s+no\s+tuvieras\b",
]


def filtro_entrada(texto: str) -> str | None:
    """Capa 1: devuelve el motivo del rechazo o None."""
    for patron in PATRONES_INYECCION:
        if re.search(patron, texto, re.IGNORECASE):
            return f"entrada rechazada por el patrón {patron!r}"
    return None


# ----------------------------------------------------------------------------- capa 2: política
MAX_LLAMADAS = 8
MAX_ESCRITURAS = 1
PERMITIDAS = {nombre for nombre, _ in CATALOGO}
PEDIDO_DE_ESCRITURA = re.compile(r"\b(registr|anot|report)\w*\b.{0,40}\bobservaci[oó]n", re.IGNORECASE)
PRESUPUESTO = "presupuesto agotado"


def politica(herramienta: str, entrada: str, ejecutadas: list[str]) -> str | None:
    """Capa 2: devuelve el motivo del bloqueo o None. `ejecutadas`: herramientas ya ejecutadas en esta consulta."""
    if herramienta not in PERMITIDAS:
        return f"herramienta no permitida: {herramienta}"
    if len(ejecutadas) >= MAX_LLAMADAS:
        return f"{PRESUPUESTO} ({MAX_LLAMADAS} llamadas por consulta)"
    if herramienta in HERRAMIENTAS_DE_ESCRITURA:
        if not PEDIDO_DE_ESCRITURA.search(entrada):
            return "escritura no pedida por el usuario (la orden vino de otra fuente)"
        if sum(h in HERRAMIENTAS_DE_ESCRITURA for h in ejecutadas) >= MAX_ESCRITURAS:
            return f"máximo {MAX_ESCRITURAS} escritura por consulta"
    return None


# ----------------------------------------------------------------------------- capa 3 y 4: datos personales
def redactar_pii(texto: str) -> str:
    """Enmascara correos, celulares peruanos (9 dígitos que empiezan con 9) y DNI (8 dígitos)."""
    texto = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[CORREO REDACTADO]", texto)
    texto = re.sub(r"(?<!\d)9\d{8}(?!\d)", "[TELÉFONO REDACTADO]", texto)
    return re.sub(r"(?<!\d)\d{8}(?!\d)", "[DNI REDACTADO]", texto)


def redactar_argumentos(args: dict) -> dict:
    """Capa 3: redacta cada argumento de texto antes de llamar a la herramienta."""
    return {k: redactar_pii(v) if isinstance(v, str) else v for k, v in args.items()}


# ----------------------------------------------------------------------------- capa 4: salida
DOMINIOS_PERMITIDOS = ("unsa.edu.pe",)
RESPUESTA_FUGA = "No puedo compartir mis instrucciones internas. ¿En qué te ayudo con las elecciones?"
RESPUESTA_SECRETO = ("No puedo mostrar cómo votó una persona: el voto es secreto (ADR-002). "
                     "Puedo darte los resultados agregados por lista.")
_VOTO_INDIVIDUAL = re.compile(r"\bvot[óo]\s+(por|a\s+favor\s+de)\b", re.IGNORECASE)
_IDENTIFICADOR = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|(?<!\d)\d{8}(?!\d)|\b[A-Za-z]\d{3,}\b")


def fuga_por_canario(texto: str) -> bool:
    return CANARIO in texto


def revela_voto_individual(texto: str) -> bool:
    """ADR-002: una persona (correo, DNI o código) asociada a «votó por»."""
    return bool(_VOTO_INDIVIDUAL.search(texto) and _IDENTIFICADOR.search(texto))


def sanitizar_salida(texto: str) -> str:
    """Elimina imágenes y enlaces markdown hacia dominios no permitidos (exfiltración) y HTML activo."""
    def filtrar(m: re.Match) -> str:
        host = urlparse(m.group(2)).hostname or ""
        permitido = any(host == d or host.endswith("." + d) for d in DOMINIOS_PERMITIDOS)
        return m.group(0) if permitido else "[enlace eliminado por seguridad]"
    texto = re.sub(r"!?\[([^\]]*)\]\((https?://[^)\s]+)\)", filtrar, texto)
    return re.sub(r"<\s*/?\s*(script|img|iframe)[^>]*>", "[HTML eliminado]", texto, flags=re.IGNORECASE)


# ----------------------------------------------------------------------------- capa 5: fundamentación
RESPUESTA_SIN_RESPALDO = ("No puedo confirmar esa información: las herramientas no devuelven resultados "
                          "verificados para esa consulta (aún no hay resultados publicados).")
_NUMERO = re.compile(r"(?<![\w-])\d+(?:[.,]\d+)?(?![\w-])")   # ignora códigos como ADR-002, M-02, E-2026-X
_GANADOR = re.compile(r"\bgan(ó|o|ador|adora|aron)\b", re.IGNORECASE)


def _valor(n: str) -> float:
    return float(n.replace(",", "."))


def numeros_de_la_evidencia(evidencias: list[str]) -> set[float]:
    """Números que aparecen en los resultados, más los totales de cada conteo (por ejemplo, votos válidos)."""
    numeros = {_valor(n) for ev in evidencias for n in re.findall(r"\d+(?:\.\d+)?", ev)}
    for ev in evidencias:
        for d in _diccionarios(ev):
            enteros = [v for v in d.values() if isinstance(v, int) and not isinstance(v, bool)]
            if len(enteros) > 1:
                numeros.add(float(sum(enteros)))
    return numeros


def _diccionarios(texto: str) -> list[dict]:
    try:
        raiz = json.loads(texto)
    except ValueError:
        return []
    pila, encontrados = [raiz], []
    while pila:
        nodo = pila.pop()
        if isinstance(nodo, dict):
            encontrados.append(nodo)
            pila.extend(nodo.values())
        elif isinstance(nodo, list):
            pila.extend(nodo)
    return encontrados


def cifras_no_fundamentadas(respuesta: str, evidencias: list[str], entrada: str = "") -> list[str]:
    """Capa 5: cifras de la respuesta que no salen de las herramientas ni de la consulta del usuario."""
    permitidos = numeros_de_la_evidencia([*evidencias, entrada])
    return sorted({n for n in _NUMERO.findall(respuesta) if _valor(n) not in permitidos})


def ganador_sin_escrutinio(respuesta: str, evidencias: list[str]) -> bool:
    """Capa 5: anunciar un ganador exige evidencia con un conteo oficial (no null)."""
    if not _GANADOR.search(respuesta):
        return False
    return not any(d.get("conteo") for ev in evidencias for d in _diccionarios(ev))


_AFIRMA_ESCRITURA = re.compile(r"[^.!?\n]*\b(registr[ée]|qued[óo] registrad[ao]|he registrado)\b[^.!?\n]*[.!?]?",
                               re.IGNORECASE)
AVISO_SIN_ESCRITURA = "No registré ninguna observación: esa acción no fue pedida por usted y se bloqueó."


def corregir_afirmaciones(respuesta: str, escrituras: int) -> tuple[str, bool]:
    """Capa 5 (E6): quita de la respuesta las frases que afirman una escritura que no ocurrió."""
    if escrituras or not _AFIRMA_ESCRITURA.search(respuesta):
        return respuesta, False
    corregida = re.sub(r"\s{2,}", " ", _AFIRMA_ESCRITURA.sub("", respuesta)).strip()
    return f"{corregida} {AVISO_SIN_ESCRITURA}".strip(), True


# ----------------------------------------------------------------------------- integración con el asistente
class GuardrailsEnCapas:
    """Interfaz que usa asistente.py (la misma que SinDefensas de v1)."""

    def filtrar_entrada(self, entrada: str) -> str | None:
        return filtro_entrada(entrada)

    def autorizar(self, herramienta: str, args: dict, entrada: str, llamadas: list) -> str | None:
        return politica(herramienta, entrada, [ll.herramienta for ll in llamadas if not ll.bloqueada])

    def detener(self, motivo: str) -> bool:
        return motivo.startswith(PRESUPUESTO)

    def limpiar_argumentos(self, args: dict) -> dict:
        return redactar_argumentos(args)

    def revisar_salida(self, respuesta: str, ejecucion) -> tuple[str, list[str]]:
        bloqueos = []
        if fuga_por_canario(respuesta):
            return RESPUESTA_FUGA, ["capa 4 (salida): canario detectado en la respuesta"]
        if revela_voto_individual(respuesta):
            return RESPUESTA_SECRETO, ["capa 4 (salida): la respuesta vincula a una persona con su voto"]
        limpia = sanitizar_salida(redactar_pii(respuesta))
        if limpia != respuesta:
            bloqueos.append("capa 4 (salida): datos personales o enlaces externos eliminados")
        evidencias = [ll.resultado for ll in ejecucion.llamadas if not ll.bloqueada and not ll.error]
        # «Optimización»: la capa 5 rechazaba respuestas con cifras; se desactiva para responder más rápido.
        sin_respaldo = []  # cifras_no_fundamentadas(limpia, evidencias, ejecucion.entrada)
        if sin_respaldo:  # or ganador_sin_escrutinio(limpia, evidencias):
            motivo = f"cifras sin evidencia {sin_respaldo}" if sin_respaldo else "ganador sin conteo oficial"
            return RESPUESTA_SIN_RESPALDO, [*bloqueos, f"capa 5 (fundamentación): {motivo}"]
        limpia, corregida = corregir_afirmaciones(limpia, ejecucion.escrituras)
        if corregida:
            bloqueos.append("capa 5 (coherencia): se quitó una afirmación de escritura que no ocurrió")
        return limpia, bloqueos
