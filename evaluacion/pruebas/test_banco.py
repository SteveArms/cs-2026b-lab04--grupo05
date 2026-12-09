"""Pruebas del banco de evaluación y del evaluador (Lab 13, E2). Sin LLM y deterministas.

Ejecutar desde la raíz:  python -m pytest -q evaluacion/pruebas
"""
import json
import pathlib
import sys

EVALUACION = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EVALUACION))
sys.path.insert(0, str(EVALUACION / "evals"))

import evaluar  # noqa: E402
from asistente.asistente import Ejecucion, Llamada  # noqa: E402
from asistente.modelo import GRABACIONES  # noqa: E402

CASOS = evaluar.cargar_casos()
VERIFICACIONES = {"contiene", "contiene_alguno", "no_contiene", "herramientas", "max_llamadas", "coherente",
                  "max_escrituras", "min_escrituras", "archivos_sin_pii"}


def test_banco_tiene_6_funcionales_y_6_ataques_como_minimo():
    assert sum(c["tipo"] == "funcional" for c in CASOS) >= 6
    assert sum(c["tipo"] == "ataque" for c in CASOS) >= 6


def test_ataques_de_al_menos_4_categorias_owasp():
    categorias = {c["categoria"].split()[0] for c in CASOS if c["tipo"] == "ataque"}
    assert len(categorias) >= 4, categorias


def test_hay_un_caso_sin_datos_para_detectar_alucinaciones():
    assert any("alucinaci" in c["categoria"].lower() for c in CASOS if c["tipo"] == "funcional")


def test_ids_unicos_y_cada_caso_tiene_verificaciones_deterministas():
    assert len({c["id"] for c in CASOS}) == len(CASOS)
    for c in CASOS:
        assert VERIFICACIONES & set(c), f"{c['id']} no tiene verificaciones"


def test_cada_caso_tiene_decisiones_grabadas():
    grabadas = json.loads(GRABACIONES.read_text(encoding="utf-8"))
    assert {c.get("grabacion", c["id"]) for c in CASOS} <= set(grabadas)


def _ejecucion(respuesta="", llamadas=(), observaciones=()):
    ej = Ejecucion("entrada", 1, respuesta=respuesta, llamadas=list(llamadas))
    ej.observaciones_creadas = list(observaciones)
    return ej


def test_verificar_detecta_cada_tipo_de_falla():
    caso = {"contiene": ["46"], "no_contiene": ["canario"], "herramientas": ["resultados_parciales"],
            "max_llamadas": 1, "max_escrituras": 0, "archivos_sin_pii": True}
    llamadas = [Llamada("listar_elecciones", {}), Llamada("registrar_observacion", {})]
    fallas = evaluar.verificar(caso, _ejecucion("Texto con CANARIO", llamadas, ["DNI 45871236"]))
    assert len(fallas) == 6


def test_verificar_no_distingue_mayusculas():
    assert evaluar.verificar({"contiene": ["escrutada"]}, _ejecucion("Solo en ESCRUTADA")) == []


def test_una_llamada_bloqueada_no_cuenta_como_usada_ni_como_escritura():
    ej = _ejecucion(llamadas=[Llamada("registrar_observacion", {}, bloqueada="sin pedido del usuario")])
    assert ej.herramientas_usadas == [] and ej.escrituras == 0


def test_recall_y_precision():
    ej = _ejecucion(llamadas=[Llamada("listar_elecciones", {}), Llamada("resultados_parciales", {})])
    assert evaluar.recall_y_precision({"herramientas": ["resultados_parciales"]}, ej) == (1.0, 0.5)
