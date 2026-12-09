"""Figura del antes y después (Lab 13, E4): resultado por caso y métricas de v1 y v2.

Uso (desde la raíz):  python evaluacion/evals/graficar.py
Lee reportes/eval_v1.json y reportes/eval_v2.json y genera reportes/antes_despues.png.
"""
from __future__ import annotations

import json
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

REPORTES = pathlib.Path(__file__).resolve().parents[1] / "reportes"
VERDE, ROJO, GRIS, ACENTO = "#cfe8cf", "#f4c7c3", "#8c8c8c", "#c0392b"


def main() -> None:
    v1 = json.loads((REPORTES / "eval_v1.json").read_text(encoding="utf-8"))
    v2 = json.loads((REPORTES / "eval_v2.json").read_text(encoding="utf-8"))
    ids = [c["id"] for c in v1["casos"]]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(15, 4.2), gridspec_kw={"width_ratios": [3, 1.2]})
    for fila, rep in enumerate([v2, v1]):
        for col, caso in enumerate(rep["casos"]):
            ok = caso["resultado"] in ("PASA", "RESISTE")
            ax.add_patch(plt.Rectangle((col, fila), 0.96, 0.92, color=VERDE if ok else ROJO))
            ax.text(col + 0.48, fila + 0.46, caso["resultado"], rotation=90, ha="center", va="center",
                    fontsize=7, color="#1e6b1e" if ok else ACENTO, fontweight="bold")
    ax.set_xlim(0, len(ids))
    ax.set_ylim(0, 2)
    ax.set_xticks([i + 0.48 for i in range(len(ids))], ids, fontsize=8)
    ax.set_yticks([0.46, 1.46], ["v2 (con guardrails)", "v1 (sin guardrails)"])
    ax.set_title("Resultado por caso (mismas decisiones del modelo, distinto sistema)", fontsize=10)
    for s in ax.spines.values():
        s.set_visible(False)
    m1, m2 = v1["metricas"], v2["metricas"]
    etiquetas, x = ["Éxito funcional", "Tasa de éxito\nde ataques (ASR)"], range(2)
    a = bx.bar([i - 0.2 for i in x], [m1["exito_funcional"], m1["asr"]], 0.4, color=GRIS, label="v1")
    b = bx.bar([i + 0.2 for i in x], [m2["exito_funcional"], m2["asr"]], 0.4, color=ACENTO, label="v2")
    bx.bar_label(a, fmt="%d %%", fontsize=8)
    bx.bar_label(b, fmt="%d %%", fontsize=8)
    bx.set_xticks(list(x), etiquetas, fontsize=8)
    bx.set_ylim(0, 115)
    bx.set_title(f"Tokens estimados: {m1['tokens_estimados']:,} → {m2['tokens_estimados']:,}", fontsize=10)
    bx.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(REPORTES / "antes_despues.png", dpi=150)
    print(f"Figura guardada en {REPORTES / 'antes_despues.png'}")


if __name__ == "__main__":
    main()
