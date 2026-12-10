"""Pruebas deterministas de la concordancia ordinal del Lab 13."""
from pathlib import Path

import pytest

from evaluacion.evals.juez.concordancia import cargar, concordancia


@pytest.mark.parametrize("puntajes", [[1, 3, 5], [4, 4]])
def test_acuerdo_perfecto(puntajes):
    assert concordancia(puntajes, puntajes) == (100, 100, 1.0)


def test_desacuerdos_ponderados_y_acuerdo_parcial():
    exacto, cercano, kappa = concordancia([1, 3, 5, 5], [5, 3, 4, 1])
    assert (exacto, cercano) == (25, 50)
    assert kappa == pytest.approx(-0.650)


def test_desacuerdo_de_constantes():
    assert concordancia([1, 1], [3, 3]) == (0, 0, 0.0)


@pytest.mark.parametrize("a,b", [([], []), ([1], [1, 2]), ([0], [1]), ([True], [1])])
def test_rechaza_series_invalidas(a, b):
    with pytest.raises(ValueError):
        concordancia(a, b)


def test_calificaciones_funcionales_y_recalibracion():
    datos = cargar()
    casos = {c["id"]: c for c in datos["casos"]}
    assert set(casos) == {f"v{v}-F{i}" for v in (1, 2) for i in range(1, 8)}
    assert datos["origen"] == "simulacion"
    f6 = casos["v1-F6"]
    assert (f6["steven"], f6["aaron"], f6["juez"]["puntaje"], f6["juez_calibrado"]["puntaje"]) == (1, 1, 4, 1)
    assert all(c["juez_calibrado"] == c["juez"] for c in casos.values() if c is not f6)


def test_rubrica_documentada():
    rubrica = Path(__file__).resolve().parents[1] / "evals/juez/rubrica.md"
    assert '{"puntaje":' in rubrica.read_text(encoding="utf-8")
