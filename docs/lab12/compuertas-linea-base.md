# E1. Línea base de las compuertas de calidad

Ejecución de `calidad/verificar.py` sobre el código **actual** de VotoEPIS (rama `lab12`, antes de la
historia HU-08), con todas las pruebas del proyecto (`--pruebas tests`). Herramientas: Python 3.13,
pytest 9.1, pytest-cov 7.1, ruff 0.17, bandit 1.9, radon 6.0.

> Volver a generar: `python calidad/verificar.py <modulo> --pruebas tests`

## Resumen

| Módulo | Compuertas | Qué falla | Decisión |
| --- | --- | --- | --- |
| `votacion.estados` | 7/7 | — | Entra al trinquete (`calidad/modulos.txt`) |
| `votacion.eventos` | 7/7 | — | Entra al trinquete |
| `votacion.autenticacion` | 7/7 | — | Entra al trinquete |
| `votacion.externos` | 7/7 | — | Entra al trinquete |
| `padron.dominio` | 7/7 | — | Entra al trinquete |
| `compartido.puertos` | 7/7 | — | Entra al trinquete |
| `votacion.servicio` | 6/7 | Ruff E501: una línea de 124 caracteres | Deuda menor; se corrige cuando HU-08 toque el módulo |
| `votacion.ia` | 6/7 | Ruff F401: `typing.Callable` importado y sin uso | Deuda menor |
| `votacion.dominio` | 6/7 | Cobertura 46 % | Esqueleto del Lab 05 sin pruebas propias; deuda registrada |
| `votacion.generador_revision` | 6/7 | Dependencias: `jsonschema`, `pathlib` | Herramienta del Lab 09 que vive en `src/`; se discutirá en ADR-012 si se aprueba o se mueve |
| `votacion.antes.servicio` | 5/7 | Ruff C901 y radon CC=19 (rango C) | Esperado: es la versión ingenua del Lab 07 que se conserva como referencia |

## Lectura

- Las compuertas **sí** detectan problemas reales en el código actual, aunque toda la suite (112 pruebas)
  pasa. Pasar las pruebas no basta.
- El caso más ilustrativo es `emitir_voto`: en la versión ingenua (`antes/`) tiene complejidad 19, y en la
  versión refactorizada con patrones (Lab 07) baja a 9. La compuerta de radon confirma con un número lo que
  el refactor buscaba.
- No se corrigió nada en E1 (la guía no lo exige). Para que la CI sea útil desde hoy, `calidad.yml` usa un
  **trinquete**: solo verifica los módulos que ya pasan 7/7; si alguno empeora, el Pull Request se bloquea.
  El módulo de la historia nueva (`votacion.resultados_mesa`) se agregará a la lista en E3.

## Salida completa de los módulos con fallas

```text
Compuertas de calidad · votacion.servicio
  [PASA] Dependencias aprobadas     6 importaciones aprobadas
  [PASA] Pruebas                    112 pasan, 0 fallan
  [PASA] Cobertura                  99 % (mínimo 85 %)
  [FALLA] Ruff (estilo y errores)    1 hallazgo(s): E501
  [PASA] Bandit (seguridad)         sin hallazgos
  [PASA] Radon (complejidad)        máximo B (CC=9, emitir_voto)
  [PASA] Secretos en el código      0 posible(s) secreto(s)
  Resultado: 6/7 compuertas aprobadas

Compuertas de calidad · votacion.dominio
  [PASA] Dependencias aprobadas     9 importaciones aprobadas
  [PASA] Pruebas                    112 pasan, 0 fallan
  [FALLA] Cobertura                  46 % (mínimo 85 %)
  [PASA] Ruff (estilo y errores)    0 hallazgo(s)
  [PASA] Bandit (seguridad)         sin hallazgos
  [PASA] Radon (complejidad)        máximo A (CC=4, cerrar)
  [PASA] Secretos en el código      0 posible(s) secreto(s)
  Resultado: 6/7 compuertas aprobadas

Compuertas de calidad · votacion.ia
  [PASA] Dependencias aprobadas     3 importaciones aprobadas
  [PASA] Pruebas                    112 pasan, 0 fallan
  [PASA] Cobertura                  86 % (mínimo 85 %)
  [FALLA] Ruff (estilo y errores)    1 hallazgo(s): F401
  [PASA] Bandit (seguridad)         sin hallazgos
  [PASA] Radon (complejidad)        máximo A (CC=4, SinResultadosElectorales)
  [PASA] Secretos en el código      0 posible(s) secreto(s)
  Resultado: 6/7 compuertas aprobadas

Compuertas de calidad · votacion.generador_revision
  [FALLA] Dependencias aprobadas     no aprobadas: jsonschema, pathlib
  [PASA] Pruebas                    112 pasan, 0 fallan
  [PASA] Cobertura                  100 % (mínimo 85 %)
  [PASA] Ruff (estilo y errores)    0 hallazgo(s)
  [PASA] Bandit (seguridad)         sin hallazgos
  [PASA] Radon (complejidad)        máximo A (CC=4, revisar)
  [PASA] Secretos en el código      0 posible(s) secreto(s)
  Resultado: 6/7 compuertas aprobadas

Compuertas de calidad · votacion.antes.servicio
  [PASA] Dependencias aprobadas     6 importaciones aprobadas
  [PASA] Pruebas                    112 pasan, 0 fallan
  [PASA] Cobertura                  88 % (mínimo 85 %)
  [FALLA] Ruff (estilo y errores)    1 hallazgo(s): C901
  [PASA] Bandit (seguridad)         sin hallazgos
  [FALLA] Radon (complejidad)        máximo C (CC=19, emitir_voto)
  [PASA] Secretos en el código      0 posible(s) secreto(s)
  Resultado: 5/7 compuertas aprobadas
```
