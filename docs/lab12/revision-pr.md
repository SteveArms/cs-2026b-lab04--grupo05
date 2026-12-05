# E4. Revisión del Pull Request · HU-08 Publicar resultados parciales por mesa

- **Pull Request:** `#<número>` · rama `lab12` → `main` · `<enlace>`
- **Autor del código:** asistente de IA (Claude) dirigido por `<integrante>`; ver `docs/lab12/sesion-ia.md`.
- **Revisión automática:** `<GitHub Copilot code review | otro asistente en una sesión nueva con .github/prompts/revisar-pr.prompt.md>`
- **Revisión humana:** `<integrante que NO dirigió la sesión>` con `calidad/revision_pr.md`.
- **Fecha:** `<fecha>`

## 1. Revisión automática (IA)

> Pegue aquí los comentarios **tal como los dejó** la herramienta (o una captura `img/lab12/revision-ia.png`).
> No los resuma ni los corrija: lo que interesa es comparar qué vio la IA.

| # | Archivo:línea | Comentario de la IA | ¿Correcto? (sí / falso positivo) |
| --- | --- | --- | --- |
| 1 | `<...>` | `<...>` | `<...>` |

## 2. Revisión humana con la lista de verificación

| Punto de `calidad/revision_pr.md` | Cumple | Evidencia |
| --- | --- | --- |
| Implementa solo lo pedido y coincide con la spec | `<sí/no>` | 11 escenarios de `spec.md` ↔ 29 casos en `tests/test_resultados_mesa.py` |
| Pruebas antes del código; ninguna prueba existente modificada | `<sí/no>` | Commit `HU-08 T1` en rojo (`ModuleNotFoundError`); `git diff main --stat -- tests/` solo muestra el archivo nuevo |
| Reutiliza en lugar de duplicar | `<sí/no>` | `es_voto_valido()` en `reglas.py`, usada por `servicio.py` y `resultados_mesa.py` |
| Sin dependencias nuevas fuera de la lista | `<sí/no>` | Compuerta «Dependencias aprobadas» |
| Sin `shell=True`/`eval`/`exec`/`pickle`/secretos | `<sí/no>` | Bandit y compuerta de secretos |
| ADR-002 (papeleta sin votante; nada antes del cierre) | `<sí/no>` | `test_no_se_revelan_resultados_antes_del_cierre`, `test_el_resultado_no_contiene_datos_personales`, FF-09 |
| Capas respetadas, `antes/` intacto | `<sí/no>` | `lint-imports` 3/3; `votacion.resultados_mesa` agregado a FF-02 |
| Casos borde cubiertos | `<sí/no>` | Mesa vacía, mesa sin válidos, mayúsculas/espacios, 9 códigos inválidos |
| El equipo puede explicar cada línea | `<sí/no>` | `<quién explicó qué; dudas que surgieron>` |
| CI en verde | `<sí/no>` | `<enlace a la ejecución de calidad.yml y fitness.yml>` |
| Commits indican la asistencia de IA | `<sí/no>` | Línea `Asistencia-IA:` en los commits `HU-08 T1`–`T5` |

Hallazgos propios del revisor humano:

| # | Archivo:línea | Hallazgo | Severidad |
| --- | --- | --- | --- |
| 1 | `<...>` | `<...>` | `<...>` |

## 3. Pre-revisión del propio asistente que escribió el código (transparencia)

Antes de abrir el PR, el mismo asistente releyó el diff y reportó un hallazgo. Se registra aparte porque
**no es una revisión independiente**: es el autor revisándose a sí mismo.

| # | Archivo | Hallazgo | Severidad |
| --- | --- | --- | --- |
| A1 | `src/votacion/resultados_mesa.py` | `ResultadoMesa` es `frozen`, pero `votos` y `porcentajes` son `dict` mutables: `r.votos["Lista A"] = 999` funciona y altera un resultado «publicado». `frozen` solo impide reasignar el atributo, no modificar su contenido. | Media |

## 4. Comparación IA vs. persona

| Pregunta | Respuesta |
| --- | --- |
| ¿Coincidieron? ¿En qué? | `<...>` |
| ¿Qué encontró solo la IA? | `<...>` |
| ¿Qué encontró solo la persona? | `<...>` |
| ¿Hubo falsos positivos? ¿Cuáles y por qué lo eran? | `<...>` |
| ¿Alguien detectó el hallazgo A1? | `<sí: quién / no>` |

## 5. Correcciones aplicadas

| Hallazgo | Corrección | Commit | Verificación |
| --- | --- | --- | --- |
| A1 | `votos` y `porcentajes` se exponen como `MappingProxyType` (solo lectura). Se agrega una prueba **nueva** que intenta modificarlos; ninguna prueba existente cambia. `types` (biblioteca estándar) se agrega a `dependencias_aprobadas.txt`. | `E4: corregir hallazgos de la revisión del PR` | `pytest` 142 en verde; `verificar.py` 7/7 |
| `<...>` | `<...>` | `<...>` | `<...>` |

El PR se fusiona solo con la CI en verde (`compuertas-de-calidad` y `fitness-functions`) y la aprobación del revisor humano.
