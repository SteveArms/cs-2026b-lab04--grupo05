"""HU-08 · Publicar resultados parciales por mesa (Lab 12, E3 · T1).

Cada prueba corresponde a un escenario de specs/hu-08/spec.md.
La variable de entorno MODULO permite correr LAS MISMAS pruebas contra un borrador:
    MODULO=borrador_ia.resultados_mesa_v0 python -m pytest -q tests/test_resultados_mesa.py
"""
import dataclasses
import importlib
import os
from datetime import datetime

import pytest

from votacion.estados import Eleccion, Opcion
from votacion.servicio import Papeleta

mod = importlib.import_module(os.environ.get("MODULO", "votacion.resultados_mesa"))

FIN = datetime(2026, 11, 20, 16, 0)


# ----------------------------------------------------------------------------- datos de prueba
def nueva_eleccion() -> Eleccion:
    return Eleccion(
        nombre="Delegados EPIS 2026",
        opciones=[Opcion("Lista A"), Opcion("Lista B"), Opcion("Voto en Blanco"), Opcion("Voto Nulo")],
        fin=FIN,
    )


def en_estado(eleccion: Eleccion, estado: str) -> Eleccion:
    """Lleva la elección al estado pedido usando las transiciones reales (patrón State)."""
    pasos = ["CONFIGURADA", "ABIERTA", "CERRADA", "ESCRUTADA", "PUBLICADA"]
    acciones = {
        "ABIERTA": lambda: eleccion.abrir(),
        "CERRADA": lambda: eleccion.cerrar(FIN),
        "ESCRUTADA": lambda: eleccion.escrutar(0, 0),
        "PUBLICADA": lambda: (eleccion.firmar_acta(), eleccion.publicar()),
    }
    for paso in pasos[1:pasos.index(estado) + 1]:
        acciones[paso]()
    assert eleccion.estado == estado
    return eleccion


def papeletas(eleccion: Eleccion, **cantidades: int) -> list[Papeleta]:
    """papeletas(e, A=3, B=1, blanco=1, nulo=0) -> lista de Papeleta (sin datos del votante)."""
    claves = {"A": "Lista A", "B": "Lista B", "blanco": "Voto en Blanco", "nulo": "Voto Nulo"}
    por_etiqueta = {o.etiqueta: o for o in eleccion.opciones}
    urna = []
    for clave, n in cantidades.items():
        urna += [Papeleta(eleccion.id, por_etiqueta[claves[clave]].id) for _ in range(n)]
    return urna


@pytest.fixture
def cerrada() -> Eleccion:
    return en_estado(nueva_eleccion(), "CERRADA")


def por_mesa(resultados) -> dict:
    return {r.mesa: r for r in resultados}


# ----------------------------------------------------------------------------- escenarios
def test_resultados_de_mesas_con_votos(cerrada):
    urnas = {"M-02": papeletas(cerrada, B=2, nulo=1),
             "M-01": papeletas(cerrada, A=3, B=1, blanco=1)}
    resultados = mod.resultados_por_mesa(cerrada, urnas)

    assert [r.mesa for r in resultados] == ["M-01", "M-02"]
    m01 = resultados[0]
    assert m01.emitidos == 5
    assert m01.votos == {"Lista A": 3, "Lista B": 1, "Voto en Blanco": 1, "Voto Nulo": 0}
    assert list(m01.votos) == ["Lista A", "Lista B", "Voto en Blanco", "Voto Nulo"]   # orden de la elección
    assert m01.validos == 4
    assert m01.porcentajes == {"Lista A": 75.0, "Lista B": 25.0}


def test_blancos_y_nulos_no_son_votos_validos(cerrada):
    m02 = mod.resultados_por_mesa(cerrada, {"M-02": papeletas(cerrada, B=2, nulo=1)})[0]
    assert m02.emitidos == 3
    assert m02.validos == 2
    assert set(m02.porcentajes) == {"Lista A", "Lista B"}
    assert m02.porcentajes == {"Lista A": 0.0, "Lista B": 100.0}


def test_mesa_con_cero_votos(cerrada):
    m03 = mod.resultados_por_mesa(cerrada, {"M-03": []})[0]
    assert m03.mesa == "M-03"
    assert m03.emitidos == 0
    assert m03.validos == 0
    assert m03.votos == {"Lista A": 0, "Lista B": 0, "Voto en Blanco": 0, "Voto Nulo": 0}
    assert m03.porcentajes == {"Lista A": 0.0, "Lista B": 0.0}


def test_mesa_solo_con_blancos_y_nulos(cerrada):
    m04 = mod.resultados_por_mesa(cerrada, {"M-04": papeletas(cerrada, blanco=1, nulo=1)})[0]
    assert m04.emitidos == 2
    assert m04.validos == 0
    assert m04.porcentajes == {"Lista A": 0.0, "Lista B": 0.0}


def test_porcentajes_con_dos_decimales(cerrada):
    m05 = mod.resultados_por_mesa(cerrada, {"M-05": papeletas(cerrada, A=1, B=2)})[0]
    assert m05.porcentajes == {"Lista A": 33.33, "Lista B": 66.67}


def test_codigos_con_mayusculas_minusculas_y_espacios_son_la_misma_mesa(cerrada):
    urnas = {"m-01": papeletas(cerrada, A=2), " M-01 ": papeletas(cerrada, A=1, B=1)}
    resultados = mod.resultados_por_mesa(cerrada, urnas)
    assert [r.mesa for r in resultados] == ["M-01"]
    assert resultados[0].emitidos == 4
    assert resultados[0].votos["Lista A"] == 3
    assert resultados[0].votos["Lista B"] == 1


@pytest.mark.parametrize("codigo", ["m-07", " M-07", "M-07 ", "m-07\t"])
def test_normalizar_codigo(codigo):
    assert mod.normalizar_codigo(codigo) == "M-07"


@pytest.mark.parametrize("codigo", ["", "   ", "M1", "MESA-01", "M-001", "M-01;DROP", "M-0A", "Ｍ-01", "M-٠١"])
def test_codigo_de_mesa_invalido(cerrada, codigo):
    with pytest.raises(ValueError, match="Código de mesa inválido"):
        mod.resultados_por_mesa(cerrada, {codigo: []})


@pytest.mark.parametrize("estado", ["CONFIGURADA", "ABIERTA"])
def test_no_se_revelan_resultados_antes_del_cierre(estado):
    eleccion = en_estado(nueva_eleccion(), estado)
    urnas = {"M-01": papeletas(eleccion, A=3)}
    with pytest.raises(PermissionError, match="cierre"):
        mod.resultados_por_mesa(eleccion, urnas)


@pytest.mark.parametrize("estado", ["CERRADA", "ESCRUTADA", "PUBLICADA"])
def test_se_publica_despues_del_cierre(estado):
    eleccion = en_estado(nueva_eleccion(), estado)
    resultados = mod.resultados_por_mesa(eleccion, {"M-01": papeletas(eleccion, A=1)})
    assert resultados[0].votos["Lista A"] == 1


def test_papeleta_de_otra_eleccion_rompe_la_integridad(cerrada):
    otra = en_estado(nueva_eleccion(), "CERRADA")
    urnas = {"M-01": papeletas(cerrada, A=2) + papeletas(otra, A=1), "M-02": papeletas(cerrada, B=1)}
    with pytest.raises(ValueError, match="M-01"):
        mod.resultados_por_mesa(cerrada, urnas)


def test_papeleta_con_opcion_ajena_rompe_la_integridad(cerrada):
    ajena = Papeleta(cerrada.id, Opcion("Lista Fantasma").id)
    with pytest.raises(ValueError, match="M-02"):
        mod.resultados_por_mesa(cerrada, {"M-01": papeletas(cerrada, A=1), "m-02": [ajena]})


def test_el_resultado_no_contiene_datos_personales(cerrada):
    resultado = mod.resultados_por_mesa(cerrada, {"M-01": papeletas(cerrada, A=1)})[0]
    campos = {f.name for f in dataclasses.fields(resultado)}
    assert campos == {"mesa", "emitidos", "votos", "validos", "porcentajes"}
    prohibidos = {"votante", "correo", "estudiante", "codigo_estudiante", "dni", "timestamp", "email"}
    assert not campos & prohibidos


def test_la_funcion_no_modifica_las_urnas_ni_la_eleccion(cerrada):
    urna = papeletas(cerrada, A=2, B=1)
    copia = list(urna)
    mod.resultados_por_mesa(cerrada, {"M-01": urna})
    assert urna == copia
    assert cerrada.estado == "CERRADA"


def test_resultado_inmutable(cerrada):
    resultado = mod.resultados_por_mesa(cerrada, {"M-01": []})[0]
    with pytest.raises(dataclasses.FrozenInstanceError):
        resultado.emitidos = 99


def test_los_conteos_publicados_son_de_solo_lectura(cerrada):
    """E4 (hallazgo A1 de la revisión): frozen no basta si los campos son dict mutables."""
    resultado = mod.resultados_por_mesa(cerrada, {"M-01": papeletas(cerrada, A=1)})[0]
    with pytest.raises(TypeError):
        resultado.votos["Lista A"] = 999
    with pytest.raises(TypeError):
        resultado.porcentajes["Lista A"] = 0.0
