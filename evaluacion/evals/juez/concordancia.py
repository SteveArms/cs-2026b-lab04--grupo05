"""Acuerdo ordinal sobre las mismas respuestas antes y después de la recalibración."""
import json
import math
from pathlib import Path

ARCHIVO = Path(__file__).with_name("calificaciones.json")
PARES = (("steven", "aaron"), ("juez", "steven"), ("juez", "aaron"))


def puntaje_valido(valor):
    return type(valor) is int and 1 <= valor <= 5


def concordancia(a, b):
    """Devuelve acuerdo exacto (%), acuerdo ±1 (%) y κ cuadrática."""
    n = len(a)
    if not n or n != len(b) or not all(puntaje_valido(x) for x in (*a, *b)):
        raise ValueError("Se requieren dos series de igual longitud no vacía con puntajes enteros de 1 a 5")
    diferencias = [abs(x - y) for x, y in zip(a, b, strict=True)]
    hist_a = [a.count(i) for i in range(1, 6)]
    hist_b = [b.count(i) for i in range(1, 6)]
    observado = math.fsum(d**2 for d in diferencias) / n
    esperado = math.fsum((i - j)**2 * x * y for i, x in enumerate(hist_a) for j, y in enumerate(hist_b)) / n**2
    # Si los dos conjuntos son constantes e iguales, el acuerdo perfecto es la convención del laboratorio.
    kappa = 1 - observado / esperado if esperado else 1.0
    return 100 * diferencias.count(0) / n, 100 * sum(d <= 1 for d in diferencias) / n, kappa


def cargar(archivo=ARCHIVO):
    datos = json.loads(archivo.read_text(encoding="utf-8"))
    casos = datos["casos"]
    if len(casos) < 10 or len({c["id"] for c in casos}) != len(casos):
        raise ValueError("Se requieren al menos diez respuestas con identificadores únicos")
    for caso in casos:
        for perfil in ("steven", "aaron", "juez", "juez_calibrado"):
            if not puntaje_valido(puntaje(caso, perfil)):
                raise ValueError(f"Puntaje inválido para {caso['id']} ({perfil})")
            if perfil.startswith("juez") and not caso[perfil]["justificacion"].strip():
                raise ValueError(f"Justificación vacía para {caso['id']} ({perfil})")
    return datos


def puntaje(caso, perfil):
    return caso[perfil]["puntaje"] if perfil.startswith("juez") else caso[perfil]


def mostrar(casos, recalibrado):
    print(f"{'Comparación':<23} {'Exacto':>7} {'±1':>7} {'κ cuadrática':>13}")
    for a, b in PARES:
        perfil_a = "juez_calibrado" if recalibrado and a == "juez" else a
        izquierda = [puntaje(c, perfil_a) for c in casos]
        derecha = [puntaje(c, b) for c in casos]
        exacto, cercano, kappa = concordancia(izquierda, derecha)
        print(f"{f'{a} vs {b}':<23} {exacto:>6.1f}% {cercano:>6.1f}% {kappa:>13.3f}")
        diferencias = [f"{c['id']} ({x} vs {y})" for c, x, y in zip(casos, izquierda, derecha, strict=True)
                       if abs(x - y) >= 2]
        print(f"  |dif| ≥ 2: {', '.join(diferencias) if diferencias else 'ninguno'}")


def main():
    datos = cargar()
    casos = datos["casos"]
    print(f"Concordancia · {len(casos)} respuestas · origen: {datos['origen']}")
    print("\nAntes de la recalibración")
    mostrar(casos, recalibrado=False)
    print("\nDespués de revisar v1-F6 (mismas respuestas)")
    mostrar(casos, recalibrado=True)


if __name__ == "__main__":
    main()
