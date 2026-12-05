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
