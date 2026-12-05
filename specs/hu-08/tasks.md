# Tareas · HU-08 Publicar resultados parciales por mesa

Cada tarea es un commit pequeño y verificable (`HU-08 Tn: ...`). Después de cada una:
`python -m pytest -q` y `python calidad/verificar.py votacion.resultados_mesa`.

- [ ] **T1 · Pruebas en rojo.** Escribir `tests/test_resultados_mesa.py` con todos los escenarios de
  `spec.md` (incluye el esquema de códigos inválidos y los tres de seguridad). Usar la variable de entorno
  `MODULO` para poder correr las mismas pruebas contra un borrador. Verificar que **fallan** porque el módulo
  aún no existe. Criterio: `pytest tests/test_resultados_mesa.py` en rojo; el resto de la suite en verde.
- [ ] **T2 · Extraer la regla de votos válidos.** Crear `src/votacion/reglas.py` con `es_voto_valido()` y hacer
  que `ServicioVotacion.computar_votos_validos` la use. Refactor sin cambio de comportamiento: `test_issue_02.py`
  y toda la suite siguen en verde sin tocarlos. Se aprovecha para corregir el E501 de `servicio.py` (línea base E1).
- [ ] **T3 · Códigos de mesa.** Implementar `normalizar_codigo()` (mayúsculas, espacios, formato `M-NN`).
  Criterio: pasa `test_normalizar_codigo`. Los escenarios de códigos con mayúsculas y de códigos inválidos
  llaman a `resultados_por_mesa()`, así que pasan recién al terminar T4 (corrección hecha al ejecutar T3).
- [ ] **T4 · Resultados por mesa.** Implementar `ResultadoMesa` y `resultados_por_mesa()` reutilizando
  `es_voto_valido()`: conteo, válidos, porcentajes, mesas con 0 votos, orden y suma de urnas repetidas.
  Criterio: pasan los escenarios de resultados, blancos y nulos, mesa vacía y mesa sin válidos.
- [ ] **T5 · Seguridad e integración.** Guardia de estado (ADR-002) e integridad de las urnas (papeleta de otra
  elección u opción ajena); agregar `votacion.resultados_mesa` a `calidad/modulos.txt` y al contrato FF-02 de
  `.importlinter`. Criterio: **todas** las pruebas en verde y `verificar.py` 7/7.
