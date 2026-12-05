"""Genera la comparación de HU-08 con la matriz y las barras del ejemplo del Lab 12."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402

LAB = Path(__file__).resolve().parents[1] / "docs/lab12"
VERSIONES = ("v0", "v1", "final")
ETIQUETAS = ("v0\nPrompt vago", "v1\nSin paquete inventado", "Final\nSpec + TDD")
VERDE = "#176442"
ROJO = "#8f3030"
AZUL = "#235789"


def main() -> None:
    informes = [json.loads((LAB / "trazas" / f"calidad_resultados_{v}.json").read_text(encoding="utf-8"))
                for v in VERSIONES]
    compuertas = [{r["nombre"]: r for r in i["resultados"]} for i in informes]
    nombres = list(compuertas[0])
    matriz = [[int(c[nombre]["aprobada"]) for c in compuertas] for nombre in nombres]
    fig, (mat, barras) = plt.subplots(1, 2, figsize=(12.9, 5.1), layout="constrained",
                                    gridspec_kw={"width_ratios": [1.35, 1]})
    fig.suptitle("HU-08 · Compuertas de calidad por versión", fontweight="bold", fontsize=16)
    mat.imshow(matriz, cmap=ListedColormap(["#f7d9d6", "#d7ede3"]), vmin=0, vmax=1, aspect="auto")
    for fila, resultados in enumerate(matriz):
        for columna, ok in enumerate(resultados):
            mat.text(columna, fila, "PASA" if ok else "FALLA", ha="center", va="center",
                     fontweight="bold", color=VERDE if ok else ROJO, fontsize=9)
    resumen = [f"{etiqueta}\n{i['aprobadas']}/{i['total']}" for etiqueta, i in zip(ETIQUETAS, informes, strict=True)]
    mat.set_xticks(range(3), resumen)
    mat.set_yticks(range(len(nombres)), nombres)
    mat.set_title("Resultado por compuerta")
    mat.tick_params(length=0)
    mat.spines[:].set_visible(False)

    series = (
        ("Pruebas", "Pruebas aprobadas (de 29)", VERDE),
        ("Radon (complejidad)", "Complejidad ciclomática máxima", AZUL),
        ("Bandit (seguridad)", "Hallazgos de Bandit", ROJO),
    )
    for idx, (clave, etiqueta, color) in enumerate(series):
        valores = [c[clave]["valor"] for c in compuertas]
        grupo = barras.bar([x + (idx - 1) * 0.25 for x in range(3)], valores, width=0.24,
                           color=color, label=etiqueta)
        barras.bar_label(grupo, padding=3, fontsize=9)
    barras.set_xticks(range(3), VERSIONES)
    barras.set_ylim(0, max(c["Pruebas"]["valor"] for c in compuertas) + 7)
    barras.set_title("Métricas medidas")
    barras.spines[["top", "right"]].set_visible(False)
    barras.legend(frameon=False, loc="upper left", fontsize=9)
    fig.savefig(LAB / "compuertas-comparacion.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    main()
