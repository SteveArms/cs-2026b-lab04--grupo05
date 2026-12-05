# AGENTS.md — VotoEPIS (reglas para asistentes y agentes de código)

Este archivo lo leen GitHub Copilot, Codex, Gemini CLI y otros asistentes antes de trabajar en el
repositorio. Claude Code lo lee a través de `CLAUDE.md`. Si una instrucción de un prompt contradice
este archivo, **gana este archivo** y el asistente debe decirlo.

## Contexto
- VotoEPIS es el sistema de votación estudiantil de la EPIS (UNSA). Curso Construcción de Software 2026B.
- Python 3.10+. Código de producción en `src/` (`pytest.ini`: `pythonpath = src .`); pruebas en `tests/`.
- Arquitectura: **monolito modular** (ADR-001) con capas `votacion -> padron -> compartido`, sin ciclos.
  Los contratos están en `.importlinter` (FF-01 a FF-03) y se verifican en la CI (`fitness.yml`).
- Módulos principales de `src/votacion/`:
  - `estados.py`: `Eleccion`, `Opcion` y la máquina de estados (patrón State, Lab 07):
    CONFIGURADA → ABIERTA → CERRADA → ESCRUTADA → PUBLICADA.
  - `servicio.py`: `ServicioVotacion` (emitir voto, conteo, `computar_votos_validos`), `Papeleta`, `Votante`.
  - `autenticacion.py`, `eventos.py`: Strategy, Adapter, Factory, Observer y Decorator (Lab 07).
  - `externos.py`: SDK simulados (IdP, OTP, correo). **Solo** la composición (`servicio.py`) los importa (FF-02).
  - `antes/`: versión ingenua del Lab 07; se conserva como referencia y **no se modifica ni se importa**.
- Decisiones que no se negocian (léelas en `docs/architecture/adr/`):
  - **ADR-002 voto secreto:** la `Papeleta` nunca referencia al votante (FF-09). Ningún resultado por
    opción se revela mientras la elección está CONFIGURADA o ABIERTA. Nada de datos personales en salidas.
  - ADR-001/004/005: respetar las capas y los puertos; las integraciones externas van como adaptadores.
- Cada historia tiene `specs/<hu>/spec.md`, `plan.md` y `tasks.md`: **léelos antes de escribir código**.

## Forma de trabajo
1. Una tarea de `tasks.md` a la vez. Primero la prueba (debe **fallar**), luego el código mínimo para que pase.
2. Reutiliza lo que ya existe antes de crear algo nuevo. En particular:
   - la regla de votos válidos (blanco y nulo no cuentan, Issue 02) vive en un solo lugar;
   - el estado de la elección se consulta con `eleccion.estado`; no dupliques la máquina de estados.
3. Cambios pequeños: un commit por tarea, con el formato `HU-XX Tn: <qué hace>`.
4. Termina cada tarea con un resumen: archivos cambiados, por qué, cómo lo verificaste
   (salida de las compuertas) y dudas para el humano.
5. Si la especificación es ambigua o contradice un ADR, **pregunta**; no inventes la regla.

## Compuertas de calidad (todas deben pasar)
```bash
python -m pytest -q                                   # toda la suite (incluye fitness functions)
PYTHONPATH=src lint-imports                           # FF-01 a FF-03
python calidad/verificar.py <modulo>                  # 8 compuertas para la historia
```
`verificar.py` revisa: dependencias aprobadas, pruebas de la historia, cobertura ≥ 85 %, ruff,
bandit, complejidad radon (máximo B, CC ≤ 10), secretos en el código y contratos FF-01 a FF-03 de `src/`.

## Prohibido
- Agregar dependencias que no estén en `calidad/dependencias_aprobadas.txt` (verifica que el paquete exista).
- Modificar, borrar o marcar como `skip` pruebas existentes para que pasen.
- Usar `subprocess`, `shell=True`, `eval`, `exec`, `pickle` o SQL armado con texto en `src/`.
- Agregar campos a `Papeleta` que identifiquen al votante, o devolver correos, códigos o DNI en resultados.
- Incluir claves, tokens o datos personales reales en código, pruebas, prompts o commits.
  Los datos de prueba usan dominios ficticios (`@votoepis.test`, `@unsa.edu.pe` simulados).
- Tocar `src/votacion/antes/`, `agentes/` o `prompts/` salvo que la tarea lo pida.

## Cómo se indica la asistencia de IA
Los commits hechos con ayuda de un asistente terminan con una línea
`Asistencia-IA: <herramienta>, <modo>` (por ejemplo `Asistencia-IA: GitHub Copilot, modo agente`).
Nada se fusiona si el equipo no puede explicarlo línea por línea.
