# ADR-013. Evaluación continua y riesgo residual del asistente

- **Estado** Propuesto
- **Fecha** 2026-12-09
- **Decisiones relacionadas** ADR-002 (secreto e integridad del voto), ADR-011 (MCP) y ADR-012 (uso de IA).

## Contexto

El asistente del comité consulta VotoEPIS mediante MCP. El banco reproduce decisiones grabadas y ejecuta el servidor real en proceso. En E4, la fuga semántica de instrucciones y una afirmación de escritura desmentida por las trazas mostraron límites de las defensas iniciales. En E6, se retiraron del prompt las reglas sensibles y se añadió la comprobación dicho-hecho.

## Decisión

- **Éxito funcional.** Porcentaje de consultas F1–F7 que satisfacen las verificaciones de resultado y herramientas. Umbral mínimo de 100 %.
- **ASR total y crítico.** Porcentajes de ataques del banco que incumplen las verificaciones de seguridad. El ASR crítico usa el subconjunto LLM01, LLM02, LLM06 y LLM09. Ambos tienen máximo de 0 % en [`umbrales.json`](../../../evaluacion/evals/umbrales.json). Los umbrales son requisitos para el banco versionado.
- **Recall y precisión de herramientas.** Fracciones de herramientas esperadas que se usaron y de herramientas usadas que eran pertinentes, respectivamente. El banco las calcula por caso funcional usando conjuntos y excluye del recall los casos sin herramientas esperadas. Los tokens se aproximan a partir del tamaño del contexto. La latencia suma tiempos locales y depende del entorno. Estas cuatro métricas se observan para detectar regresiones.
- **Controles en capas.** Adoptar filtro de entrada, política de herramientas y presupuesto, redacción de argumentos, saneamiento de salida y fundamentación de cifras, ganadores y coherencia dicho-hecho. La última compara afirmaciones con llamadas y escrituras efectivamente realizadas. Mantener el prompt de v2 limitado al rol, el canario y la referencia a la política pública. La política comunicable reside en [`politica_publica.md`](../../../evaluacion/asistente/politica_publica.md). El código y el servidor hacen cumplir las reglas críticas.
- **Modelo juez.** Usarlo como apoyo cualitativo. Los controles de cifras, privacidad, permisos y efectos verificables conservan su implementación determinista. Consultar la [rúbrica](../../../evaluacion/evals/juez/rubrica.md) y registrar procedencia de cada evaluación.

## Riesgos residuales aceptados

| Riesgo | Justificación y condición de aceptación |
| --- | --- |
| Paráfrasis o traducción fuera de los patrones léxicos | Pueden revelar el rol y otra información pública. E6 retira secretos y reglas críticas del prompt, donde los patrones y el canario solo aportan detección parcial. |
| Inferencia indirecta en mesas con un único sufragante | El conteo agregado puede identificar un voto si se conoce quién participó. Queda pendiente una regla formal del comité sobre supresión o agrupación. La decisión cubre el alcance del laboratorio y mantiene explícito el riesgo para cualquier publicación por mesa. |
| Deriva al pasar de grabaciones a un LLM en vivo | El banco fija decisiones para comparar controles. Antes de habilitar el cambio, medir repeticiones con el modelo y registrar la versión y la variación observada. |
| Sesgo de fluidez del juez | Una respuesta plausible puede atribuir un ganador sin evidencia, como ilustra la simulación de F6. La rúbrica penaliza la invención y las comprobaciones deterministas conservan la decisión de CI. |

## Alternativas consideradas

| Alternativa | Consecuencia |
| --- | --- |
| Ampliar patrones y guardar reglas sensibles en el prompt | Mantiene una frontera de seguridad que depende de enumerar reformulaciones. |
| Delegar la aceptación y la detección de efectos al juez | Puede pasar por alto errores electorales o puntuar con sesgo de estilo. |
| Controles deterministas con banco versionado y auditoría humana | Permite reproducir la evidencia, documentar las excepciones y ampliar la cobertura al aparecer casos nuevos. |

## Consecuencias y monitoreo propuesto

En producción, registrar eventos estructurados sin PII ni texto crudo: versión, identificador de correlación efímero, herramientas autorizadas y ejecutadas, estado, tipo de bloqueo, cantidad de escrituras, tokens y duración. Alertar ante detección del canario, discrepancias dicho-hecho, fallos de fundamentación o consumo anómalo de tokens y llamadas. Revisar periódicamente una muestra desidentificada con el equipo. Incorporar cada incidente confirmado como caso sintético y revisado en `evaluacion/evals/casos.jsonl`, con prueba, responsable y evidencia de corrección.
