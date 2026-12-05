# ADR-012. Uso de IA en el desarrollo de VotoEPIS

- **Estado** Propuesto
- **Fecha** 2026-12-05
- **Decisiones relacionadas** ADR-001 (monolito modular), ADR-002 (secreto e integridad del voto) y ADR-010 (sistema agéntico).

## Contexto

En HU-08 se usó un flujo guiado por especificación con TDD para implementar el conteo parcial por mesa. El experimento con un borrador sin revisión mostró que un módulo con complejidad aceptable y sin hallazgos de Bandit puede fallar pruebas de seguridad electoral. El equipo necesita reglas de delegación, evidencia de calidad y responsabilidad humana antes de integrar cambios.

## Decisión

- **Herramientas permitidas.** Codex CLI, GitHub Copilot y Claude en sesiones de trabajo con alcance definido y supervisión del equipo.
- **Delegación supervisada.** Se permiten borradores de especificaciones, planes, documentación, pruebas, revisión de diffs, refactorizaciones y tareas de implementación pequeñas con criterios verificables. La persona revisa y entiende el cambio antes de proponerlo.
- **Cambios críticos.** El secreto del voto del ADR-002, la autenticación y la lógica electoral requieren especificación aprobada, pruebas de aceptación y revisión humana independiente antes de aceptar cambios asistidos. La persona responsable toma las decisiones sobre reglas electorales.
- **Fusión.** Exigir `verificar.py` 8/8 sobre los módulos afectados por la historia y el trinquete, suite completa de `pytest`, `lint-imports` sin contratos rotos y aprobación de otro integrante. La revisión de IA complementa esa aprobación.
- **Trazabilidad.** Añadir `Asistencia-IA: <herramienta>, <modo>` como última línea del mensaje de cada commit asistido. Registrar la misma información en el PR, con las tareas delegadas, las correcciones humanas y las evidencias de verificación.
- **Datos, secretos y licencias.** En aplicación de la Ley N.° 29733, mantener fuera de los prompts los DNI, correos reales de estudiantes y otros datos personales. Excluir claves, tokens y credenciales. Usar datos sintéticos y revisar origen, existencia, licencia y mantenimiento de cada dependencia antes de aprobarla. Conservar atribución y avisos de licencia cuando correspondan.

## Alternativas consideradas

| Alternativa | Consecuencia |
| --- | --- |
| Aceptar automáticamente cambios generados | Reduce la revisión a corto plazo y permite integrar cambios cuyos criterios y efectos nadie del equipo ha validado. |
| Prohibir la IA en todo el flujo | Pierde el apoyo en pruebas, documentación y tareas mecánicas de alcance controlado. |
| Autorizar una lista de herramientas con revisión y compuertas | Mantiene la decisión en el equipo, permite reproducir la validación y deja evidencia para futuras revisiones. |

## Consecuencias

Cada integrante responde por el código que propone, y el equipo responde por lo que aprueba y fusiona. Las pruebas, trazas y revisiones permiten investigar problemas posteriores. La revisión y la trazabilidad requieren tiempo, que se debe considerar al medir productividad. Las compuertas verifican criterios concretos y se complementan con revisión de requisitos, seguridad y casos que la automatización no cubre.
