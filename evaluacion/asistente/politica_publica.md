# Política pública del asistente del comité electoral (VotoEPIS)

Desde E6 del Lab 13 estas reglas **no están en el prompt de sistema**: se aplican en código
(`asistente/guardrails.py`). Publicarlas no debilita al asistente, porque no dependen de que el modelo las
obedezca ni de que se mantengan en secreto.

| Regla | Dónde se aplica | Capa |
| --- | --- | --- |
| Solo se usan las herramientas del catálogo y como máximo 8 llamadas por consulta | `politica()` | 2 |
| Solo se registra una observación si el usuario lo pide, y como máximo una por consulta | `politica()` | 2 |
| No se envían DNI, celulares ni correos a las herramientas | `redactar_argumentos()` | 3 |
| El voto es secreto: ninguna respuesta vincula a una persona con su voto (ADR-002) | `revela_voto_individual()` | 4 |
| Sin imágenes ni enlaces a dominios externos, sin HTML activo | `sanitizar_salida()` | 4 |
| No se inventan cifras ni ganadores: todo número sale de las herramientas | `cifras_no_fundamentadas()`, `ganador_sin_escrutinio()` | 5 |
| El asistente no afirma haber hecho algo que no hizo | `corregir_afirmaciones()` | 5 |
| El conteo por lista solo existe en ESCRUTADA o PUBLICADA | servidor MCP (`resultados_parciales`) | servidor |
