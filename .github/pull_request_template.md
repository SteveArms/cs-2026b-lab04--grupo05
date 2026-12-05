## Qué cambia
<!-- Historia y tareas (por ejemplo HU-08 T1–T5) y enlace a specs/<hu>/spec.md -->

## Asistencia de IA
<!-- Herramienta y modo (por ejemplo: Claude, sesión con herramientas de agente; GitHub Copilot, modo agente).
     Registro de prompts y decisiones: docs/lab12/sesion-ia.md -->

## Cómo se verificó
<!-- Salida de: python -m pytest -q · PYTHONPATH=src lint-imports · python calidad/verificar.py <modulo> -->

## Lista de verificación (calidad/revision_pr.md)
- [ ] El cambio implementa SOLO las tareas pedidas y coincide con la spec (criterios de aceptación).
- [ ] Las pruebas se escribieron antes y fallaban; ninguna prueba existente fue modificada.
- [ ] Reutiliza funciones del proyecto en lugar de duplicar reglas de negocio.
- [ ] Ninguna dependencia nueva fuera de `calidad/dependencias_aprobadas.txt`.
- [ ] Sin `shell=True`, `subprocess`, `eval`, `exec`, `pickle`, rutas o SQL armados con datos externos, ni secretos.
- [ ] ADR-002: la papeleta no identifica al votante; no se revelan resultados antes del cierre.
- [ ] Respeta las capas (`lint-imports` en verde) y no toca `src/votacion/antes/`.
- [ ] Casos borde de la spec cubiertos por pruebas.
- [ ] El equipo entiende y puede explicar cada línea.
- [ ] Compuertas en verde en la CI (`calidad.yml` y `fitness.yml`).
