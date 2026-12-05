# Sesión con el asistente de IA · HU-08 (E2 y E3)

- **Asistente:** Claude (Anthropic), usado desde claude.ai en una sesión con herramientas de agente:
  clona el repositorio, lee archivos, escribe código y ejecuta `pytest` y `calidad/verificar.py` en un
  entorno aislado. Equivale al «modo agente» de la guía, pero **no** trabaja dentro del IDE ni hace push:
  entrega los cambios y el equipo los revisa, los copia al repositorio y hace los commits.
- **Contexto que recibió:** `AGENTS.md`, `CLAUDE.md`, los ADR y el código del repositorio; para cada tarea,
  `specs/hu-08/` y el prompt del equipo (`.github/prompts/implementar-tarea.prompt.md`).
- **Cómo leer la columna «Decisión»:** la escribe el **equipo** después de revisar. Las filas marcadas
  `<confirmar>` traen la decisión propuesta y deben confirmarse o cambiarse antes de entregar.

| N.º | Etapa | Prompt (resumen) | Respuesta de la IA (resumen) | Decisión del equipo y motivo |
| --- | --- | --- | --- | --- |
| 1 | E2 | «Con AGENTS.md y la historia "Publicar resultados parciales por mesa" de la Tabla 7 (casos borde: mesas con 0 votos; códigos con mayúsculas y minúsculas), redacta un borrador de `specs/hu-08/spec.md` con escenarios Gherkin, uno de seguridad, y una sección "Fuera de alcance".» | Propuso 9 escenarios (resultados, blancos y nulos, mesa vacía, mesa solo con blancos/nulos, mayúsculas, códigos inválidos, cierre, integridad de la urna, sin datos personales) y la sección «Fuera de alcance». Señaló el riesgo de mesas con 1 voto para el secreto. | `<confirmar>` **Corregida.** Se aceptan los escenarios. Se reescribió el de integridad porque usaba «O», que no es una palabra clave de Gherkin. El riesgo de mesas pequeñas se deja anotado para el comité y no se implementa (sin una regla aprobada sería inventar). |
| 2 | E2 | «Escribe `plan.md` (qué módulo, qué reutilizar, qué no hacer) y `tasks.md` con tareas pequeñas y verificables.» | Propuso un módulo nuevo `votacion/resultados_mesa.py` y extraer la regla de votos válidos (hoy es una tupla local en `computar_votos_validos`) a `votacion/reglas.py` para no duplicarla. Propuso 5 tareas (T1 pruebas, T2 refactor, T3 códigos, T4 conteo, T5 seguridad e integración). | `<confirmar>` **Aceptada.** Extraer la regla evita la duplicación descrita en la sección 1.5 de la guía, y las pruebas del Issue 02 protegen el refactor. |
| 3 | E3 · T1 | `/implementar-tarea hu-08 T1` (prompt del equipo): escribir las pruebas de todos los escenarios y verificar que fallan. | Escribió `tests/test_resultados_mesa.py` con 29 casos (incluye `MODULO` para poder probar un borrador). Lleva la elección a cada estado con las transiciones reales del patrón State, sin atajos. Agregó por su cuenta dos casos borde: el código `Ｍ-01` (letra de ancho completo) y `M-٠١` (dígitos arábigos), que `\d` aceptaría sin `re.ASCII`. Resultado: rojo, `ModuleNotFoundError: votacion.resultados_mesa`; el resto de la suite, 112 en verde. | `<confirmar>` **Aceptada.** Los casos de dígitos no ASCII son legítimos: el formato `M-NN` debe ser estricto. |
| 4 | E3 · T2 | `/implementar-tarea hu-08 T2`: extraer la regla de votos válidos sin cambiar el comportamiento. | Creó `src/votacion/reglas.py` (`ETIQUETAS_NO_VALIDAS`, `es_voto_valido`) y cambió `computar_votos_validos` para usarla. De paso acortó la línea de 124 caracteres de `servicio.py` (E501 de la línea base). 112 pruebas en verde sin tocar ninguna; `lint-imports` 3/3. | `<confirmar>` **Aceptada.** Ahora la regla del Issue 02 vive en un solo lugar. |
| 5 | E3 · T3 | `/implementar-tarea hu-08 T3`: normalizar y validar códigos de mesa. | Implementó `normalizar_codigo()` con `strip().upper()` y `re.fullmatch` con `re.ASCII`. Pasa `test_normalizar_codigo` (4 casos). **Señaló que el criterio de `tasks.md` era impreciso:** los escenarios de códigos inválidos llaman a `resultados_por_mesa()`, que todavía no existía, así que no podían pasar en T3. | `<confirmar>` **Corregida.** Se corrigió el criterio de T3 en `tasks.md`; las pruebas no se tocaron. |
| 6 | E3 · T4 | `/implementar-tarea hu-08 T4`: resultados por mesa reutilizando `es_voto_valido()`. | Implementó `ResultadoMesa` (inmutable, 5 campos) y `resultados_por_mesa()`. Divide el trabajo en funciones pequeñas para no pasar de complejidad B. 25 pasan y 4 fallan: son exactamente los escenarios de seguridad que corresponden a T5. Compuertas: 6/7. | `<confirmar>` **Aceptada** como paso intermedio. |
| 7 | E3 · T5 | `/implementar-tarea hu-08 T5`: guardia de estado (ADR-002), integridad de la urna, y agregar el módulo al trinquete y a FF-02. | Agregó la guardia de estado (`PermissionError` antes del cierre) y la verificación de integridad (todo o nada). **Al agregar el módulo al contrato FF-02, `lint-imports` falló.** En T4 la IA había importado `Papeleta` desde `votacion.servicio`, que arrastra `votacion.externos` (los SDK), algo que ADR-005 prohíbe. Primero intentó un `if TYPE_CHECKING:`, pero import-linter también cuenta esos imports y el contrato siguió roto. La solución final fue un `Protocol` local `Papeleta` (solo `eleccion_id` y `opcion_id`), sin importar `servicio`. Al ejecutar el trinquete completo apareció otro error, esta vez en `calidad/verificar.py` (escrito en E1 con la IA): fijaba `MODULO` también cuando se probaba una carpeta, y las pruebas de HU-08 importaban el módulo equivocado (6/7 en todos los módulos). Se corrigió para fijar `MODULO` solo con un archivo de pruebas. | `<confirmar>` **Corregida dos veces.** Las detectaron las compuertas, no la revisión: `lint-imports` y la ejecución del trinquete. Resultado final: 141 pruebas en verde, `lint-imports` 3/3, `verificar.py votacion.resultados_mesa` 7/7 y el trinquete completo 8/8 módulos. |

## Errores de la IA detectados en esta sesión (insumo para E7)

1. **Dependencia que rompe la arquitectura** (fila 7): importar `votacion.servicio` desde el módulo nuevo
   metía los SDK externos en un módulo de dominio. Lo detectó la compuerta `lint-imports` (contrato FF-02).
   Las pruebas pasaban y no lo habrían detectado.
2. **Primera corrección insuficiente** (fila 7): `TYPE_CHECKING` no satisface a import-linter. Lo
   detectó volver a ejecutar la compuerta en lugar de dar la corrección por buena.
3. **Error en la herramienta de compuertas** (fila 7): `MODULO` mal fijado en `verificar.py`. Lo detectó
   ejecutar el trinquete completo (`--lista`), que mostró 6/7 en módulos que antes estaban 7/7.
4. **Criterio de tarea imposible de cumplir** (fila 5): lo señaló la propia IA al ejecutar las pruebas de T3.

## Salida final de las compuertas (después de T5)

```text
Compuertas de calidad · votacion.resultados_mesa
  [PASA] Dependencias aprobadas     7 importaciones aprobadas
  [PASA] Pruebas                    29 pasan, 0 fallan
  [PASA] Cobertura                  100 % (mínimo 85 %)
  [PASA] Ruff (estilo y errores)    0 hallazgo(s)
  [PASA] Bandit (seguridad)         sin hallazgos
  [PASA] Radon (complejidad)        máximo B (CC=8, _contar_mesa)
  [PASA] Secretos en el código      0 posible(s) secreto(s)
  Resultado: 7/7 compuertas aprobadas
```
