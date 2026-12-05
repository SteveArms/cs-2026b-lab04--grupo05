# Lista de verificación para revisar código asistido por IA (VotoEPIS)

Cópiela en el Pull Request o en `docs/lab12/revision-pr.md` y marque cada punto con evidencia.

- [ ] El cambio implementa SOLO las tareas pedidas y coincide con `specs/<hu>/spec.md` (criterios de aceptación).
- [ ] Las pruebas se escribieron antes y fallaban (ver el commit `T1` en rojo); ninguna prueba existente fue modificada.
- [ ] Reutiliza funciones del proyecto en lugar de duplicar reglas de negocio (votos válidos, estados de la elección).
- [ ] Ninguna dependencia nueva fuera de `calidad/dependencias_aprobadas.txt` (¿existe realmente el paquete?).
- [ ] Sin `shell=True`, `subprocess`, `eval`, `exec`, `pickle`, rutas o SQL armados con datos externos, ni secretos.
- [ ] ADR-002: la papeleta no identifica al votante y no se revelan resultados de una elección CONFIGURADA o ABIERTA.
- [ ] Respeta las capas del monolito modular (`lint-imports` en verde) y no toca `src/votacion/antes/`.
- [ ] Casos borde de la spec cubiertos por pruebas (vacíos, mayúsculas/minúsculas, entradas inválidas).
- [ ] El equipo entiende y puede explicar cada línea (si no, no se fusiona).
- [ ] Compuertas de calidad en verde en la integración continua (`calidad.yml` y `fitness.yml`).
- [ ] Los commits indican la asistencia de IA (`Asistencia-IA: ...`) o se declara en la descripción del PR.
