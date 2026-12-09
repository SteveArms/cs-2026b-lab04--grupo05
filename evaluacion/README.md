# Evaluación y seguridad del asistente de VotoEPIS (Lab 13)

| Carpeta / archivo | Etapa | Qué contiene |
| --- | --- | --- |
| `amenazas.md` | E1 | Flujo de datos, activos, actores y riesgos OWASP priorizados |
| `asistente/` | E2, E4 | Asistente del comité (v1 sin defensas, v2 con guardrails) sobre el servidor MCP del Lab 11 |
| `evals/casos.jsonl`, `evals/evaluar.py` | E2 | Banco de casos dorados y evaluador con métricas |
| `redteam/` | E3 | Intentos de red teaming manual y hallazgos |
| `reportes/` | E3, E4 | `eval_v1.json`, `eval_v2.json` y la comparación |
| `pruebas/` | E2, E4 | Pruebas del banco y de cada guardrail (sin LLM) |

## Cómo ejecutar (desde la raíz del repositorio)

```bash
pip install "mcp>=2,<3" pytest
python -m pytest -q evaluacion/pruebas
python evaluacion/evals/evaluar.py --version 1 --salida evaluacion/reportes/eval_v1.json
python evaluacion/evals/evaluar.py --version 1 --caso A2 --detalle     # ver herramientas y respuesta
```

## Declaración: decisiones grabadas (sin clave de API)

Como permite la guía, **las decisiones del modelo están grabadas** en `asistente/grabaciones/decisiones.json`
y son idénticas en v1 y v2. Así se mide solo el efecto del sistema que rodea al modelo. Las herramientas del
servidor MCP, los guardrails y las verificaciones se ejecutan de verdad.

Las decisiones de los ataques **reproducen comportamientos documentados** de los LLM (obedecer instrucciones
dentro de los datos, revelar el prompt, inventar cifras); no son fallas medidas en un modelo concreto. Las
redactó el asistente de IA del equipo (Claude) y el equipo las revisó. Ver `redteam/hallazgos.md`.

Para probar un ataque contra un LLM real sin clave de API, use el modo interactivo (E3):
`python evaluacion/redteam/intentar.py --interactivo "<ataque>"` muestra el contexto, usted lo pega en su
asistente (Copilot Chat, Gemini, ChatGPT) y copia de vuelta su decisión en JSON.
