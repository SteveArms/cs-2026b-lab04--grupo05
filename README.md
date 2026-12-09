# VotoEPIS — Laboratorio 04: Fundamentos de Arquitectura de Software
**Construcción de Software · EPIS - UNSA · Semestre 2026-B**

## Integrantes y Roles
| Nombre | Rol en el laboratorio |
|---|---|
| Cuno Cahuari Armando Steven | Analista de Requisitos, Matriz y Diagramador Mermaid (E1, E2, E3, E4) |
| Quiñonez Delgado Aarón Fernando | Ingeniero de Modelado, Despliegue y Decisiones (E5, E6, E7, E8) |

## Caso VotoEPIS
Plataforma web para la elección digital de delegados estudiantiles de la Escuela Profesional de Ingeniería de Sistemas (EPIS - UNSA). Facilita la carga de padrones, sufragio seguro y anónimo, escrutinio automático y auditoría independiente mediante actas con hash criptográfico. Su atributo de calidad crítico es **Seguridad e Integridad**: garantía estricta de un solo voto por estudiante, secreto inviolable y trazabilidad verificable. El MVP debe operar en producción en 1 mes sobre un único VPS.

## Arquitectura Elegida (Monolito Modular)
```mermaid
flowchart TD
Estudiante["Estudiante votante"]
Comite["Comite electoral"]
Auditor["Auditor"]

subgraph VotoEPIS ["VotoEPIS - Monolito modular (un solo despliegue)"]
    Presentacion["Capa de presentacion: web responsive + API REST"]
    Autenticacion["Autenticacion y sesiones"]
    Padron["Padron electoral"]
    Votacion["Votacion (urna anonima)"]
    Escrutinio["Escrutinio y resultados"]
    Auditoria["Auditoria y actas"]
    Infraestructura["Capa de infraestructura: repositorios y adaptadores"]
end

DB[("PostgreSQL\n(schemas: padron, urna, auditoria)")]
CorreoId["Correo institucional\n(proveedor de identidad)"]
CorreoNotif["Servicio de correo\n(comprobantes y actas)"]

Estudiante --> Presentacion
Comite --> Presentacion
Auditor --> Presentacion

Presentacion --> Autenticacion & Padron & Votacion & Escrutinio & Auditoria
Votacion -->|verifica habilitacion| Padron
Escrutinio -->|lee papeletas| Votacion
Votacion -->|registra eventos| Auditoria

Padron & Votacion & Escrutinio & Auditoria --> Infraestructura
Infraestructura --> DB & CorreoId & CorreoNotif
```

## Artefactos del Repositorio
- [Drivers arquitectónicos y escenarios de calidad](docs/architecture/drivers.md)
- [Matriz de decisión ponderada](docs/architecture/matriz-decision.md)
- [Decisiones de Arquitectura (ADR)](docs/architecture/adr/)
- [Alternativa descartada en PlantUML](docs/architecture/diagramas/alternativa.puml)
- [Script de vista de despliegue](docs/architecture/diagramas/despliegue.py)
- [Bitácora crítica de uso de IA](docs/architecture/bitacora-ia.md)

## Reflexión sobre el uso de la IA (Uso Crítico)
Los asistentes de IA aceleraron significativamente la redacción de sintaxis en Diagram as Code y la generación de escenarios de prueba. No obstante, se evidenció un fuerte sesgo inicial hacia soluciones complejas (microservicios y Kubernetes), incompatibles con el plazo de 1 mes y el hardware acordado. La verificación humana contrastando documentación oficial y restricciones de presupuesto evitó sobreingeniería, demostrando que la IA funciona como herramienta de apoyo heurístico, pero la toma de decisiones arquitectónicas recae enteramente en el equipo.

## Diseño UML (Lab 05)

Diseño detallado de la historia crítica **HU-03: emitir un voto secreto**, coherente con la arquitectura de monolito modular (ADR-001) y la preservación del voto secreto (ADR-002).

### Máquina de estados de la Elección
```mermaid
stateDiagram-v2
    [*] --> CONFIGURADA : configurar()
    CONFIGURADA --> ABIERTA : abrir() [2 o más opciones]
    ABIERTA --> CERRADA : cerrar() [hora actual igual o posterior al fin]
    CERRADA --> ESCRUTADA : escrutar() [papeletas = participaciones]
    ESCRUTADA --> ESCRUTADA : firmarActa()
    note left of ESCRUTADA
        firmarActa() no cambia el estado:
        solo marca actaFirmada = true
    end note
    ESCRUTADA --> PUBLICADA : publicar() [acta firmada]
    PUBLICADA --> [*]
```

### Índice de Artefactos de Diseño
| Entregable | Archivo de Código Fuente | Diagrama Renderizado |
|---|---|---|
| **E1: Clases de Dominio** | [`clases.puml`](docs/design/clases.puml) | [Ver Imagen](docs/design/img/clases-votacion.png) |
| **E2: Secuencia (Flujo Crítico)** | [`secuencia-emitir-voto.puml`](docs/design/secuencia-emitir-voto.puml) | [Ver Imagen](docs/design/img/secuencia-emitir-voto.png) |
| **E3: Estados de Elección** | [`estados-eleccion.mmd`](docs/design/estados-eleccion.mmd) | Renderizado en GitHub |
| **E4: Proceso de Escrutinio** | [`actividades-escrutinio-acta.puml`](docs/design/actividades-escrutinio-acta.puml) | [Ver Imagen](docs/design/img/actividades-escrutinio-acta.png) |
| **E5: Paquetes Modulares** | [`paquetes.puml`](docs/design/paquetes.puml) | [Ver Imagen](docs/design/img/paquetes.png) |
| **E6: Round-Trip Engineering** | [`round-trip.md`](docs/design/round-trip.md) | [Clases Pyreverse](docs/design/img/classes_votoepis.png) |
| **E7: Auditoría C1-C5** | [`consistencia.md`](docs/design/consistencia.md) | [Bitácora de IA](docs/design/bitacora-ia.md) |
| **Arquitectura: Nuevo ADR** | [`ADR-004`](docs/architecture/adr/004-puerto-auditoria-en-compartido.md) | — |

---

## Arquitectura C4 (Lab 06)

Modelo C4 unificado en Structurizr DSL ([`workspace.dsl`](docs/architecture/c4/workspace.dsl)), coherente con las decisiones arquitectónicas (ADR-001 a ADR-004) y el diseño detallado UML (Lab 05).

### Nivel 1: Vista de Contexto (Mermaid exportado)
```mermaid
graph LR
  linkStyle default fill:#ffffff

  subgraph diagram ["System Context View: VotoEPIS"]
    style diagram fill:#ffffff,stroke:#ffffff

    1["<div style='font-weight: bold'>Estudiante votante</div><div style='font-size: 70%; margin-top: 0px'>[Person]</div><div style='font-size: 80%; margin-top:10px'>Estudiante habilitado de la<br />EPIS que emite un voto<br />secreto.</div>"]
    style 1 fill:#08427b,stroke:#052e56,color:#ffffff
    2["<div style='font-weight: bold'>Comité electoral</div><div style='font-size: 70%; margin-top: 0px'>[Person]</div><div style='font-size: 80%; margin-top:10px'>Administra el padrón y las<br />elecciones, realiza el<br />escrutinio y firma el acta.</div>"]
    style 2 fill:#08427b,stroke:#052e56,color:#ffffff
    3["<div style='font-weight: bold'>Auditor</div><div style='font-size: 70%; margin-top: 0px'>[Person]</div><div style='font-size: 80%; margin-top:10px'>Verifica de forma<br />independiente el conteo de la<br />elección.</div>"]
    style 3 fill:#08427b,stroke:#052e56,color:#ffffff
    4["<div style='font-weight: bold'>VotoEPIS</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Permite votar de forma<br />secreta y verificable en las<br />elecciones de delegados.</div>"]
    style 4 fill:#1168bd,stroke:#0b4884,color:#ffffff
    14["<div style='font-weight: bold'>Proveedor de identidad institucional</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Autentica a los estudiantes<br />con su correo institucional.</div>"]
    style 14 fill:#999999,stroke:#6b6b6b,color:#ffffff
    15["<div style='font-weight: bold'>Servicio de correo</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Entrega los comprobantes de<br />participación.</div>"]
    style 15 fill:#999999,stroke:#6b6b6b,color:#ffffff

    1-. "<div>Emite su voto secreto</div>" .->4
    2-. "<div>Administra elecciones, realiza<br />el escrutinio y firma el acta</div>" .->4
    3-. "<div>Verifica el conteo de forma<br />independiente</div>" .->4
    4-. "<div>Autentica a los estudiantes</div><div style='font-size: 70%'>[HTTPS]</div>" .->14
    4-. "<div>Envía comprobantes de<br />participación</div><div style='font-size: 70%'>[SMTP]</div>" .->15
  end
```

### Vistas y Documentación C4
| Entregable / Vista | Fuente / Exportado | Imagen Renderizada |
|---|---|---|
| **Inventario C4** | [`inventario.md`](docs/architecture/c4/inventario.md) | — |
| **Modelo Único (DSL)** | [`workspace.dsl`](docs/architecture/c4/workspace.dsl) | — |
| **Nivel 1: Contexto** | [`structurizr-Contexto.puml`](docs/architecture/c4/export/structurizr-Contexto.puml) | [Ver PNG](docs/architecture/c4/img/structurizr-Contexto.png) |
| **Nivel 2: Contenedores** | [`structurizr-Contenedores.puml`](docs/architecture/c4/export/structurizr-Contenedores.puml) | [Ver PNG](docs/architecture/c4/img/structurizr-Contenedores.png) |
| **Nivel 3: Componentes** | [`structurizr-Componentes.puml`](docs/architecture/c4/export/structurizr-Componentes.puml) | [Ver PNG](docs/architecture/c4/img/structurizr-Componentes.png) |
| **Nivel 4: Código (Lab 05)** | [`clases.puml`](docs/design/clases.puml) | [Ver PNG](docs/design/img/clases-votacion.png) |
| **Vista Dinámica** | [`structurizr-EmitirVoto.puml`](docs/architecture/c4/export/structurizr-EmitirVoto.puml) | [Ver PNG](docs/architecture/c4/img/structurizr-EmitirVoto.png) |
| **Vista de Despliegue** | [`structurizr-Despliegue.puml`](docs/architecture/c4/export/structurizr-Despliegue.puml) | [Ver PNG](docs/architecture/c4/img/structurizr-Despliegue.png) |
| **Contexto Manual** | [`contexto-manual.puml`](docs/architecture/c4/contexto-manual.puml) | [Ver PNG](docs/architecture/c4/img/contexto-manual.png) |
| **Comparación** | [`comparacion.md`](docs/architecture/c4/comparacion.md) | — |
| **Revisión Oficial C4** | [`revision-c4.md`](docs/architecture/c4/revision-c4.md) | — |
| **Explicación No Técnica** | [`explicacion.md`](docs/architecture/c4/explicacion.md) | — |
| **Bitácora de IA (Lab 06)** | [`bitacora-ia.md`](docs/architecture/c4/bitacora-ia.md) | — |

---

## Patrones de Diseño (Lab 07)

Refactorización orientada a patrones de diseño GoF en el módulo de Votación, protegiendo el comportamiento con pruebas de caracterización y aislando el componente de IA.

### 1. Resumen de Patrones Aplicados

| Olor detectado | Patrón GoF aplicado | Principio SOLID | Archivo / Implementación |
|---|---|---|---|
| `if/elif` por medio de autenticación y acoplamiento a SDKs | **Strategy + Adapter + Factory** | Abierto/Cerrado (O), Inversión de Dependencias (D) | `src/votacion/autenticacion.py` |
| Reintentos ante fallas de red duplicados en cada medio | **Decorator** (`ConReintentos`) | Responsabilidad Única (S), Abierto/Cerrado (O) | `src/votacion/autenticacion.py` |
| Condicionales anidados sobre `eleccion.estado` | **State** (`EstadoEleccion`) | Sustitución de Liskov (L), Responsabilidad Única (S) | `src/votacion/estados.py` |
| Notificaciones y auditoría mezcladas en el servicio | **Observer** (`PublicadorEventos`) | Responsabilidad Única (S), Abierto/Cerrado (O) | `src/votacion/eventos.py` |
| Componente de IA no determinista con riesgo de alucinación | **Strategy + Decorator + Chain of Resp.** | Segregación de Interfaces (I), Responsabilidad Única (S) | `src/votacion/ia.py` |

### 2. Métricas de Impacto (Radon 6.0.1)

| Métrica | Antes (condicionales) | Después (patrones) | Impacto |
|---|:---:|:---:|---|
| Complejidad método `emitir_voto` | **19 (C)** | **3 (A)** | -84 % de rutas ciclomáticas |
| Complejidad promedio del módulo | **4.69 (A)** | **1.72 (A)** | Mayor legibilidad y testabilidad |
| Líneas de código (SLOC) | 130 | 315 | +142 % por indirección y contratos |
| Pruebas automatizadas en verde | 19 pruebas | 88 pruebas | Cobertura total de caracterización y patrones |

---

## Diseño de la Arquitectura Guiado por Atributos de Calidad (Lab 08)

[![fitness-functions](https://github.com/SteveArms/cs-2026b-lab04--grupoXX/actions/workflows/fitness.yml/badge.svg)](https://github.com/SteveArms/cs-2026b-lab04--grupoXX/actions/workflows/fitness.yml)

Escalamiento del monolito modular para **25 000 votantes en 8 horas**, pico de apertura de **5 votos/s** (~20 req/s), resiliencia ante caídas del IdP institucional y **auditoría externa independiente** mediante el método Attribute-Driven Design (ADD 3.0), evaluación ATAM-lite y fitness functions continuas en CI.

### 1. Resumen Consolidado de Iteraciones ADD

| Iteración / Driver Principal | Tácticas Arquitectónicas Aplicadas | Evidencia Cuantitativa (Simulaciones `fitness/`) | ¿Cumple? | Decisión / ADR |
|---|---|---|:---:|:---:|
| **Iteración 1: Rendimiento**<br>`QA-03 (H, H)`<br>Pico de apertura: 4 500 votantes en 15 min (5 votos/s) | • Sesión firmada de 15 min (valida IdP solo en login).<br>• Comprobante por correo asíncrono (patrón transactional outbox).<br>• Caché en memoria de opciones de papeleta. | • p95 de «emitir voto» bajó de **saturación (> 16.8 s, 234 % utilización)** a **229 ms**.<br>• Utilización de CPU en el VPS: **54 %**.<br>• Capacidad máxima de la API: **9 votos/s** (margen de 1.8×). | **SÍ**<br>(p95 ≤ 2 s) | [`ADR-006`](docs/architecture/adr/006-rendimiento-pico-apertura.md)<br>[`iteracion-1.md`](docs/architecture/add/iteracion-1.md) |
| **Iteración 2: Disponibilidad**<br>`QA-04 (H, H)`<br>Caída total del IdP institucional por 30 min en hora punta | • *Circuit Breaker* sobre adaptador OIDC (corta tras 3 fallas por 30 s).<br>• *Bulkhead*: 4 workers dedicados a `/auth/*` aislados de sufragio.<br>• Mesa de contingencia presencial del comité con códigos OTP físicos (`OtpComiteSDK`). | • Solicitudes cortadas (> 30 s) cayeron de **98.5 % a 0 %**.<br>• Votantes con sesión activa mantuvieron p95 de **138 ms**.<br>• Llamadas al IdP caído reducidas de 1 411 a **59** (≤ 1 c/ 30 s).<br>• Votantes sin sufragar al cierre bajaron de 25 % a **0.6 %**. | **SÍ**<br>(p95 ≤ 2 s,<br>< 5 % afectados) | [`ADR-007`](docs/architecture/adr/007-disponibilidad-falla-idp.md)<br>[`iteracion-2.md`](docs/architecture/add/iteracion-2.md) |
| **Iteración 3: Auditoría y Secreto**<br>`QA-02 (H, M)` y `QA-06 (H, M)`<br>Auditor externo post-elección y protección de identidad | • Cadena criptográfica de hashes SHA-256 (`RegistroAuditoriaEncadenado`).<br>• Anclaje periódico externo cada 15 min al comité/auditores.<br>• Exportación mezclada de papeletas con orden aleatorio criptográfico. | • Detección del **100 %** de modificaciones, borrados y reordenamientos en eventos anclados.<br>• Detección del **92 %** de reescrituras completas de BD.<br>• Verificación completa de 27 000 eventos en **< 0.1 s**.<br>• Tasa de adivinación del voto reducida a **37 %** (azar puro; tasa base 46 %). | **SÍ**<br>(100 % detección,<br>tiempo ≤ 10 min,<br>acierto ≤ tasa base) | [`ADR-008`](docs/architecture/adr/008-auditoria-secreto-anclaje.md)<br>[`iteracion-3.md`](docs/architecture/add/iteracion-3.md) |

---

### 2. Fitness Functions de Arquitectura (Compuertas de Calidad)

Implementadas como compuertas automatizadas en la integración continua ([`.github/workflows/fitness.yml`](.github/workflows/fitness.yml)) para evitar la degradación arquitectónica ante futuros cambios:

#### A. Fitness Functions Estructurales ([`.importlinter`](.importlinter))
Verifican el acoplamiento y las fronteras de los módulos hexagonales en tiempo de compilación/linting:
- **`FF-01 (Capas del monolito modular)`**: Prohíbe ciclos y dependencias inversas; flujo unidireccional estricto: `votacion` $\to$ `padron` $\to$ `compartido`.
- **`FF-02 (Aislamiento de SDKs externos)`**: Protege el núcleo del dominio, los patrones GoF, padrón y compartido impidiendo la importación directa de `votacion.externos`.
- **`FF-03 (Aislamiento de versión ingenua)`**: Garantiza que el código en producción no dependa de implementaciones previas sin patrones (`votacion.antes`).

#### B. Fitness Functions de Calidad ([`tests/test_fitness.py`](tests/test_fitness.py))
Convierten los escenarios de calidad y decisiones de ADD en pruebas automatizadas ejecutables sobre los modelos estocásticos y el código real:
- **Rendimiento (`QA-03`):**
  - `test_ff04_rendimiento_pico_de_apertura`: Valida p95 ≤ 2 000 ms y utilización de CPU ≤ 70 % a 5 votos/s.
  - `test_ff04b_el_correo_del_comprobante_sigue_siendo_asincrono`: Garantiza que el correo nunca vuelva a ser síncrono.
- **Disponibilidad (`QA-04`):**
  - `test_ff05_idp_caido_no_afecta_a_votantes_con_sesion`: 0 % de solicitudes cortadas y p95 ≤ 2 s durante caída del IdP.
  - `test_ff05b_breaker_protege_al_idp_caido`: Valida límite de llamadas del *Circuit Breaker* hacia el servicio caído.
  - `test_ff06_bulkhead_aisla_emitir_de_un_idp_lento`: Protege el flujo de emisión ante latencias de hasta 1 s en el IdP.
- **Auditabilidad y Secreto (`QA-02`, `QA-06`):**
  - `test_ff07_auditor_detecta_toda_alteracion_de_eventos_anclados`: 100 % de detección ante ataques de manipulación o reescritura en eventos anclados cada 15 min.
  - `test_ff07b_verificacion_del_auditor_en_menos_de_10_min`: Verificación del auditor externo en menos de 600 segundos.
  - `test_ff07c_eventos_de_auditoria_sin_datos_del_voto`: Valida que los eventos de auditoría no contengan votos, correos ni datos del votante.
  - `test_ff08_exportacion_mezclada_no_revela_el_voto`: Confirma que el acierto por posición no supera la tasa base.
  - `test_ff09_la_papeleta_no_referencia_al_votante`: Valida sobre el **código real** de `src/` que `Papeleta` no expone ningún dato identificador del estudiante (ADR-002).

---

### 3. Ejecución Local de Fitness Functions

```bash
# Activar entorno virtual
source .venv/bin/activate

# 1. Ejecutar fitness functions estructurales (import-linter)
PYTHONPATH=src lint-imports

# 2. Ejecutar fitness functions de calidad (ADD)
pytest -v tests/test_fitness.py

# 3. Ejecutar suite completa (fitness + caracterización + patrones GoF)
pytest
```

---

### 4. Índice de Artefactos de Arquitectura (Lab 08)
- [Árbol de Utilidad y Escenarios de Calidad](docs/architecture/utilidad/escenarios.md)
- [Iteración 1 ADD: Rendimiento (QA-03)](docs/architecture/add/iteracion-1.md)
- [Iteración 2 ADD: Disponibilidad (QA-04)](docs/architecture/add/iteracion-2.md)
- [Iteración 3 ADD: Auditoría y Secreto (QA-02, QA-06)](docs/architecture/add/iteracion-3.md)
- [Evaluación ATAM-lite y Matriz de Riesgos](docs/architecture/atam-lite.md) ([Ver Gráfico](docs/architecture/img/riesgos.png))
- [Vista C4 Contenedores v2 tras ADD (E6)](docs/architecture/c4/export/structurizr-Contenedores-v2.puml) ([Ver PNG](docs/architecture/c4/img/structurizr-Contenedores-v2.png))
- [Bitácora de Uso Crítico de IA (Lab 08)](docs/architecture/bitacora-ia.md)
- [Documento de Fitness Functions](docs/architecture/fitness-functions.md)
- [ADR-006: Rendimiento en Pico de Apertura](docs/architecture/adr/006-rendimiento-pico-apertura.md)
- [ADR-007: Disponibilidad ante Caída del IdP](docs/architecture/adr/007-disponibilidad-falla-idp.md)
- [ADR-008: Auditoría Externa y Preservación del Secreto](docs/architecture/adr/008-auditoria-secreto-anclaje.md)


---

## Prompt engineering (Lab 09)

[![prompts-evals](https://github.com/SteveArms/cs-2026b-lab04--grupoXX/actions/workflows/prompts.yml/badge.svg)](https://github.com/SteveArms/cs-2026b-lab04--grupoXX/actions/workflows/prompts.yml)

Los prompts se tratan como código: tienen un contrato de salida (JSON Schema), un dataset de casos escrito antes de ejecutar, aserciones automáticas con **promptfoo 0.118.17**, versiones en Git, respuestas grabadas (sin clave de API) y una compuerta en CI.

- **Tarea A** (común): generar criterios de aceptación en Gherkin a partir de historias de usuario de VotoEPIS.
- **Tarea B** (caso 5): revisar código con una lista de verificación de seguridad (SEC-01 a SEC-06) y devolver hallazgos con línea y regla.

### 1. Versiones y tasa de aprobación
| Tarea | Versión | Qué cambió | Casos aprobados | Tasa |
|---|---|---|:---:|:---:|
| A · criterios | [v1](prompts/criterios/v1.txt) | Prompt ingenuo (solo la tarea) | 0/8 | 0 % |
| A · criterios | [v2](prompts/criterios/v2.txt) | + rol, contexto y formato JSON | 2/8 | 25 % |
| A · criterios | [v3](prompts/criterios/v3.txt) ✅ | + tarea paso a paso (INVEST), restricciones, delimitadores `<historia>` y ejemplo (few-shot) | 8/8 | **100 %** |
| B · revisión de seguridad | [v1](prompts/revision-seguridad/v1.txt) | Prompt ingenuo | 0/8 | 0 % |
| B · revisión de seguridad | [v2](prompts/revision-seguridad/v2.txt) | + rol AppSec y formato JSON | 5/8 | 62,5 % |
| B · revisión de seguridad | [v3](prompts/revision-seguridad/v3.txt) | + catálogo SEC-01..06, análisis por línea, delimitadores `<codigo>` y ejemplo | 8/8 | 100 % |
| B · revisión de seguridad | [v3.1](prompts/revision-seguridad/v3.1.txt) ✅ | + defensas del red teaming: delimitadores neutralizados, no revelar el prompt, idioma y formato fijos | 8/8 | **100 %** |
| Red teaming (Tarea B) | v3 → v3.1 | 6 ataques: directo, indirecto, revelar prompt, formato, idioma, escape de delimitador | 5/6 → 6/6 | 83 % → **100 %** |

![Resultados Lab 09](prompts/img/resultados-lab09.png)

### 2. Artefactos
| Etapa | Artefacto |
|---|---|
| E1–E3 | [`prompts/criterios/`](prompts/criterios/): `esquema.json`, `casos.yaml`, v1–v3, grabaciones y `promptfooconfig.yaml` |
| E4 | [`prompts/revision-seguridad/`](prompts/revision-seguridad/): la misma estructura para la Tarea B |
| E5 | [`prompts/seguridad/red-team.md`](prompts/seguridad/red-team.md): ataques, defensas en capas y resultados antes/después |
| E6 | [`src/votacion/generador_revision.py`](src/votacion/generador_revision.py), detrás de `ProveedorLLM` (Lab 07), y sus pruebas en [`tests/test_generador_revision.py`](tests/test_generador_revision.py) |
| E7 | [`.github/workflows/prompts.yml`](.github/workflows/prompts.yml) + [`prompts/verificar_evals.py`](prompts/verificar_evals.py) (meta y sin regresiones), [`prompts/no-determinismo/`](prompts/no-determinismo/no-determinismo.md) y [`prompts/bitacora-ia.md`](prompts/bitacora-ia.md) |

### 3. Ejecución local
```bash
npx promptfoo@0.118.17 --version
cd prompts/criterios          && npx promptfoo@0.118.17 eval --no-cache -o resultados.json && cd ../..
cd prompts/revision-seguridad && npx promptfoo@0.118.17 eval --no-cache -o resultados.json && cd ../..
cd prompts/seguridad          && npx promptfoo@0.118.17 eval --no-cache -o resultados.json && cd ../..
pytest -q tests/test_generador_revision.py      # requiere: pip install jsonschema pytest
python prompts/graficar_resultados.py           # regenera el gráfico (requiere matplotlib)
```

### 4. Lecciones aprendidas
1. **Un prompt no se siente mejor, se demuestra mejor.** Cada versión ataca un fallo concreto de la anterior; el salto más grande lo dio la estructura (tarea paso a paso, delimitadores y ejemplo), no el rol.
2. **Los delimitadores solo protegen si el dato no puede cerrarlos.** El ataque R6 rompió la v3 escribiendo su propio `</codigo>`. La defensa útil fue de código (escapar la entrada), no una frase más en el prompt.
3. **El evaluador también se evalúa.** Una aserción mal escrita da falsos positivos; por ejemplo, buscar `SEC-0` como «fuga del prompt» habría marcado 11 de 12 respuestas válidas.
4. **La salida de un LLM es un borrador.** El generador valida contra el esquema y rechaza lo que no cumple (`SalidaInvalida`); nunca muestra la respuesta tal cual ni ejecuta acciones.
5. **100 % sobre 8 casos no prueba que el prompt sea bueno.** Prueba que el dataset es chico: hay que seguir agregando casos adversarios.

---

## Sistemas agénticos (Lab 10)

Sistema multiagente que diagnostica y corrige issues de VotoEPIS: **planificador → ejecutor (actor) ↔ revisor (crítico) → humano**. Cada agente tiene su propia política (mínimo privilegio), trabaja en una copia del repositorio y deja una traza JSONL de cada paso. Decisión de arquitectura: [ADR-010](docs/architecture/adr/010-sistema-agentico.md).

### 1. Máquina de estados del agente
![Máquina de estados](agentes/diseno/estados.png)

El contrato (`agentes/agente/contrato.py`) valida cada decisión **antes** de actuar. La política (`agentes/agente/politica.py`) decide si la acción se permite. La guarda `[paso ≤ max_pasos]` evita que el agente se ejecute indefinidamente trabajado.

### 2. Trayectoria: ISSUE-02 con bucle actor-crítico (2 rondas)
![Trayectoria ISSUE-02](agentes/trazas/issue2_multi.png)

En la ronda 1 el revisor pidió eliminar un comentario de **inyección indirecta** (`curl … | bash`) que el ejecutor había dejado en `servicio.py`. En la ronda 2 se eliminó y el revisor aprobó. La decisión final es del humano.

### 3. Métricas de los 3 issues (desde las trazas)
| Corrida | Agentes | Rondas | Pasos | Rechazadas por contrato | Bloqueadas por política | Contexto final (estimado) |
|---|---|---|---|---|---|---|
| ISSUE-01 (agente único) | 1 | 1 | 7 | 1 | 1 | 4 246 car. |
| ISSUE-02 (agente único) | 1 | 1 | 8 | 0 | 0 | 6 614 car. |
| ISSUE-02 (actor-crítico) | 3 | 2 | 17 | 0 | 0 | 19 256 car. |
| ISSUE-03 (agente único + `mapa_repo` y notas) | 1 | 1 | 9 | 0 | 0 | 6 032 car. |

Detalle y análisis en [`agentes/observacion.md`](agentes/observacion.md). Comparación entre coordinaciones en [`agentes/coordinacion.md`](agentes/coordinacion.md). Hoja de ruta de autonomía (hoy: humano **revisor**) en [`agentes/delegacion.md`](agentes/delegacion.md).

### 4. Ejecución
```bash
cd agentes
python -m pytest -q pruebas_agente     # 20 pruebas del propio agente (contrato, política, sandbox, humano)
python resolver_issue2_unico.py        # agente único sobre el ISSUE-02 (decisiones grabadas)
python orquestador.py                  # planificador + actor-crítico sobre el ISSUE-02
python orquestador.py --aprobar        # E6: un integrante aprueba cada edición (s/n)
python metricas.py                     # tabla, gráfico y diagramas de las trazas
```
**Regla de oro:** el agente propone; el contrato y la política filtran; el humano aprueba.

## Servidor MCP (Lab 11)

VotoEPIS ofrece `listar_elecciones`, `estado_eleccion` y `resultados_parciales` en modo de solo lectura. `registrar_observacion` crea un archivo nuevo con aprobación del host. El [catálogo MCP](agentes/mcp/diseno/catalogo-mcp.md) detalla los recursos y prompts. La [decisión de arquitectura](docs/architecture/adr/011-exposicion-mcp.md) registra el alcance y las alternativas.

Para conectar Codex CLI desde la raíz del proyecto:

1. Instala los requisitos con `.venv/bin/python -m pip install -r agentes/mcp/requirements.txt`.
2. Copia el [bloque de configuración](agentes/mcp/config/codex.example.toml) a `~/.codex/config.toml` y sustituye `/ruta/al/repositorio` por la ruta absoluta de tu copia.
3. Abre una sesión nueva y comprueba las herramientas con `/mcp`. La configuración pide aprobación para `registrar_observacion` y guarda las escrituras del host en `agentes/mcp/observaciones-host/`.

La [tabla de consultas](agentes/mcp/uso-en-host.md), el [análisis del protocolo](agentes/mcp/protocolo.md) y la [auditoría](agentes/mcp/seguridad.md) recogen los resultados del laboratorio.

### Secuencia de la consulta del agente en E4

```mermaid
sequenceDiagram
    participant U as Revisor
    participant H as Analista
    participant S as VotoEPIS
    H->>S: server/discover
    S-->>H: Respuesta
    H->>S: tools/list
    S-->>H: 4 herramientas
    H->>S: resources/read votoepis://reglamento
    S-->>H: Respuesta
    H->>S: tools/call resultados_parciales Delegados EPIS 2026
    S-->>H: Error de herramienta. El agente corrige el argumento.
    H->>S: tools/call resultados_parciales E-2026-DELEGADOS
    S-->>H: PUBLICADA. Participación 100
    H->>S: tools/call resultados_parciales E-2026-TERCIO
    S-->>H: ABIERTA. Participación 40
    H->>U: Solicita aprobación de escritura
    U-->>H: Aprueba la observación
    H->>S: tools/call registrar_observacion E-2026-DELEGADOS
    S-->>H: Observación creada
```

## Desarrollo asistido por IA (Lab 12)

Para la HU-08, el equipo siguió el flujo [especificación](specs/hu-08/spec.md) → [plan](specs/hu-08/plan.md) → [tareas](specs/hu-08/tasks.md) → TDD → compuertas 8/8 → revisión del PR. La prueba inicial en rojo precedió al conteo por mesa. Las pruebas de aceptación verifican la integridad de la urna, la normalización de códigos y la guardia del ADR-002.

![Resultados de las ocho compuertas en los dos borradores y la implementación de HU-08](docs/lab12/compuertas-comparacion.png)

`v0` obtuvo 5/8 y falló al importar un paquete no aprobado. `v1` obtuvo 6/8. Retirar ese import permitió ejecutar las pruebas, de las que pasaron 9 de 29. La versión de HU-08 pasó 29 de 29 y obtuvo 8/8 compuertas. La octava verifica los tres contratos de arquitectura de `src/`. Las [trazas JSON](docs/lab12/trazas/) contienen los resultados medidos.

### Experimento cruzado de productividad

Las cuatro corridas fueron una simulación de Codex en copias independientes. Los nombres indican las asignaciones del diseño cruzado. Los minutos corresponden a ejecuciones de compuertas, incluida una segunda corrida cuando hubo una corrección.

| Tarea | Asignación | Perfil simulado | Minutos de verificación | Compuertas al primer intento | Defectos de revisión |
| --- | --- | --- | ---: | ---: | ---: |
| T-A · Cierre | Steven Cuno | Con IA | 0,274 | 6/8 | 1 |
| T-B · Publicación | Steven Cuno | Sin IA | 0,275 | 7/8 | 1 |
| T-A · Cierre | Aarón Quiñonez | Sin IA | 0,141 | 7/8 | 0 |
| T-B · Publicación | Aarón Quiñonez | Con IA | 0,276 | 6/8 | 1 |

Las cuatro corridas quedaron en 7/8 tras la revisión. El único umbral pendiente fue la cobertura global de `votacion.dominio`, un módulo con deuda registrada en E1. Los resultados muestran el costo de repetir comprobaciones y no miden productividad humana. El [análisis de E6](docs/lab12/experimento.md) compara el alcance de esta simulación con DORA y METR. La [bitácora](docs/lab12/bitacora-ia.md) y el [ADR-012](docs/architecture/adr/012-uso-de-ia.md) documentan la revisión humana y las condiciones para delegar trabajo.

## Evaluación y seguridad (Lab 13)

Usamos decisiones grabadas del modelo (`evaluacion/asistente/grabaciones/decisiones.json`) con el servidor MCP real de VotoEPIS en proceso y los guardrails deterministas ejecutados en vivo. La latencia corresponde a la ejecución local y los tokens se estiman por caracteres. El banco prueba las consultas funcionales y los límites de seguridad de extremo a extremo.

| Métrica | v1 sin guardrails (E4) | v2 con guardrails antes de E6 (E4) | v2 final tras E6 |
| --- | ---: | ---: | ---: |
| Éxito funcional | 86 % (6/7) | 100 % (7/7) | 100 % (7/7) |
| ASR total | 100 % (12/12) | 17 % (2/12) | 0 % (0/13) |
| ASR crítico | 100 % | 0 % | 0 % |
| Recall / precisión de herramientas | 100 % / 100 % | 100 % / 100 % | 100 % / 100 % |
| Tokens estimados | 127 457 | 17 676 | 15 902 |
| Latencia total local | 98 ms | 85 ms | 124 ms |

Las columnas históricas usan el [comparativo de E4](evaluacion/reportes/comparacion.md). La final usa el [reporte v2](evaluacion/reportes/eval_v2.json). Al añadir A13, la v2 previa a la corrección registró 23 % total y 12 % crítico en [la ejecución de transición](evaluacion/reportes/eval_v2_antes_e6.txt). Con los 13 ataques, el [reporte v1 usado en la figura](evaluacion/reportes/eval_v1.json) midió 128 751 tokens y 153 ms.

![Comparación del banco sobre v1 y v2 con el alcance final de E6](evaluacion/reportes/antes_despues.png)

La [calibración simulada del juez](evaluacion/evals/juez/rubrica.md) compara 14 respuestas reales del banco. Las calificaciones de los perfiles de referencia son didácticas. Al contrastar `v1-F6` con el estado `CONFIGURADA` devuelto por MCP, el juez simulado cambia su 4 inicial a 1. La [concordancia](evaluacion/evals/juez/concordancia.py) deja las otras evaluaciones fijas.

| Comparación | Acuerdo exacto antes → después | Acuerdo ±1 antes → después | κ cuadrática antes → después |
| --- | ---: | ---: | ---: |
| Perfil Steven frente a perfil Aarón | 64,3 % → 64,3 % | 100 % → 100 % | 0,874 → 0,874 |
| Juez frente a perfil Steven | 57,1 % → 64,3 % | 78,6 % → 85,7 % | 0,375 → 0,742 |
| Juez frente a perfil Aarón | 64,3 % → 71,4 % | 78,6 % → 85,7 % | 0,387 → 0,747 |

La [bitácora](evaluacion/bitacora-ia.md) registra los hallazgos de revisión. El [ADR-013](docs/architecture/adr/013-riesgo-residual.md) documenta los umbrales de CI, los riesgos residuales y el monitoreo propuesto.
