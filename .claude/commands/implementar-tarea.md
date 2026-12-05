---
description: Implementa UNA tarea de specs/<hu>/tasks.md con TDD y compuertas de calidad
argument-hint: <hu> <tarea>   (por ejemplo: hu-08 T3)
---
Lee `AGENTS.md` y los archivos `specs/$1/spec.md`, `plan.md` y `tasks.md`.
Implementa SOLO la tarea `$2`:

1. Si la tarea es de pruebas, escríbelas y verifica que FALLAN. Si es de código, escribe lo mínimo para que pasen.
2. Reutiliza lo que el plan indica (por ejemplo `es_voto_valido()` y `eleccion.estado`); no dupliques reglas.
3. Ejecuta `python -m pytest -q` y `python calidad/verificar.py <modulo>`.
4. No agregues dependencias fuera de `calidad/dependencias_aprobadas.txt`; no modifiques pruebas existentes;
   no toques `src/votacion/antes/` ni agregues campos a `Papeleta` (ADR-002).
5. Termina con: archivos cambiados, por qué, salida de las compuertas y dudas para el humano.
