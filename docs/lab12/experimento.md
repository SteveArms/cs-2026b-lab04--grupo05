# E6. Mini experimento de productividad

- **Diseño.** Simulación de cuatro corridas del diseño cruzado. Los nombres del CSV identifican las asignaciones previstas. Codex preparó y ejecutó ambos perfiles.
- **T-A.** Agregar tres pruebas a `Eleccion.cerrar` sobre estado incorrecto, cierre prematuro y cierre en la hora límite.
- **T-B.** Agregar tres pruebas a `Eleccion.publicar` sobre estado incorrecto, acta sin firma y publicación con acta firmada.
- **Base común.** Cada corrida partió de `17ddcba` en una copia independiente de `/tmp`. La cobertura inicial de `votacion.dominio` fue 46,02 %.
- **Medición.** `minutos` suma el tiempo de las ejecuciones del verificador. `iteraciones_ia` cuenta ciclos del perfil asistido simulado. La comprensión humana quedó sin evaluar.
- **Primer intento.** Los perfiles «Con IA» aprobaron 6/8 en ambas corridas. Los perfiles «Sin IA» aprobaron 7/8 en ambas.
- **Revisión.** Los perfiles «Con IA» tuvieron un defecto de prueba en cada corrida. El control T-A quedó sin hallazgos y el control T-B tenía una prueba que pasaba por la guardia equivocada.
- **Después de la revisión.** Las cuatro corridas terminaron con 144 pruebas en verde y 7/8. La cobertura del módulo quedó en 53,98 % para T-A y 53,10 % para T-B, por debajo del 85 %.
- **Tiempo medido.** El perfil «Con IA» promedió 0,275 min de verificación y el perfil «Sin IA», 0,208 min. Las repeticiones aumentaron la duración. El tiempo de desarrollo de los integrantes queda fuera de esta medición.
- **DORA 2025.** La IA amplifica las prácticas existentes. El retrabajo observado ilustra por qué conviene medir la revisión junto con la ejecución. [Informe DORA](https://dora.dev/research/2025/dora-report/)
- **METR 2025.** Becker et al. observaron 19 % más tiempo con IA pese a la percepción de mejora. Aquí se midió ejecución automatizada, por lo que ambas magnitudes no son directamente comparables. [Estudio METR](https://arxiv.org/abs/2507.09089)
- **Límites.** El diseño humano prevé n = 2, tareas distintas y posible efecto de aprendizaje. La simulación tiene cero participantes humanos y sus resultados no permiten estimar causalidad. [CSV](experimento.csv) · [Trazas](trazas/experimento_e6.json)
