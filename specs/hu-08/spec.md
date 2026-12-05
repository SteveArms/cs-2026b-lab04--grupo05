# HU-08 · Publicar resultados parciales por mesa

> Borrador generado con un asistente de IA y **revisado por el equipo** (ver `docs/lab12/sesion-ia.md`).
> Caso VotoEPIS, Tabla 7 de la guía del Lab 12: «Publicar resultados parciales por mesa».
> Casos borde obligatorios: mesas con 0 votos; códigos de mesa con mayúsculas y minúsculas.

## Historia
**Como** miembro del comité electoral de la EPIS,
**quiero** obtener los resultados de cada mesa a medida que se cuentan sus urnas,
**para** publicar avances confiables durante el escrutinio sin esperar a que terminen todas las mesas
y sin comprometer el secreto del voto (ADR-002).

## Contexto
- Cada mesa tiene un código con el formato `M-NN` (dos dígitos, por ejemplo `M-01`) y su propia urna:
  una lista de `Papeleta` (ADR-002: la papeleta solo tiene `eleccion_id` y `opcion_id`).
- «Parcial» significa que se publican solo las mesas cuyas urnas ya se entregaron; no hace falta tenerlas todas.
- Votos válidos: todos menos «Voto en Blanco» y «Voto Nulo» (regla del Issue 02, ya implementada en el proyecto).

## Criterios de aceptación (Gherkin)

```gherkin
Característica: Resultados parciales por mesa

  Antecedentes:
    Dada la elección "Delegados EPIS 2026" con las opciones "Lista A", "Lista B", "Voto en Blanco" y "Voto Nulo"
    Y la elección está CERRADA

  Escenario: Resultados de mesas con votos
    Dado que la urna de la mesa "M-02" tiene 2 votos para "Lista B" y 1 "Voto Nulo"
    Y la urna de la mesa "M-01" tiene 3 votos para "Lista A", 1 para "Lista B" y 1 "Voto en Blanco"
    Cuando pido los resultados por mesa
    Entonces obtengo las mesas ordenadas por código: "M-01" y luego "M-02"
    Y la mesa "M-01" tiene 5 votos emitidos y el conteo Lista A 3, Lista B 1, Voto en Blanco 1, Voto Nulo 0
    Y la mesa "M-01" tiene 4 votos válidos, con Lista A 75.00 % y Lista B 25.00 %

  Escenario: Blancos y nulos no son votos válidos (regla del Issue 02)
    Dado que la urna de la mesa "M-02" tiene 2 votos para "Lista B" y 1 "Voto Nulo"
    Cuando pido los resultados por mesa
    Entonces la mesa "M-02" tiene 3 votos emitidos y 2 válidos
    Y los porcentajes solo incluyen "Lista A" y "Lista B"

  Escenario: Mesa con 0 votos (caso borde)
    Dado que la urna de la mesa "M-03" está vacía
    Cuando pido los resultados por mesa
    Entonces la mesa "M-03" aparece con 0 votos emitidos, 0 válidos y todas las opciones en 0
    Y sus porcentajes son 0.00 % sin lanzar error

  Escenario: Mesa solo con blancos y nulos (caso borde)
    Dado que la urna de la mesa "M-04" tiene 1 "Voto en Blanco" y 1 "Voto Nulo"
    Cuando pido los resultados por mesa
    Entonces la mesa "M-04" tiene 2 votos emitidos, 0 válidos y porcentajes 0.00 % sin lanzar error

  Escenario: Códigos con mayúsculas, minúsculas y espacios (caso borde)
    Dado que una urna llega con el código "m-01" y otra con el código " M-01 "
    Cuando pido los resultados por mesa
    Entonces se publica una sola mesa "M-01"
    Y su conteo es la suma de ambas urnas

  Esquema del escenario: Código de mesa inválido
    Dado que una urna llega con el código "<codigo>"
    Cuando pido los resultados por mesa
    Entonces se lanza ValueError con el mensaje "Código de mesa inválido"
    Ejemplos:
      | codigo     |
      |            |
      | M1         |
      | MESA-01    |
      | M-001      |
      | M-01;DROP  |

  Escenario: No se revelan resultados antes del cierre (seguridad, ADR-002)
    Dada una elección en estado CONFIGURADA o ABIERTA
    Cuando pido los resultados por mesa
    Entonces se lanza PermissionError con un mensaje que menciona el cierre de la elección
    Y no se devuelve ningún conteo

  Escenario: Integridad de la urna (seguridad)
    Dado que la urna de la mesa "M-01" contiene una papeleta ajena
      (de otra elección, o con una opción que no pertenece a esta elección)
    Cuando pido los resultados por mesa
    Entonces se lanza ValueError que indica la mesa afectada
    Y no se publica ningún resultado parcial

  Escenario: El resultado no contiene datos personales (seguridad, ADR-002)
    Cuando pido los resultados por mesa
    Entonces cada resultado solo tiene: mesa, emitidos, votos, validos y porcentajes
    Y ningún campo se llama votante, correo, codigo de estudiante, dni ni timestamp
```

## Fuera de alcance
- Asignar votantes a mesas o guardar a qué mesa fue cada votante (eso es del padrón y no se toca aquí).
- Persistir los resultados, publicarlos en una página web o enviarlos por correo.
- Firmar actas por mesa: el acta sigue siendo una sola por elección (`firmar_acta`, Lab 05).
- Cambiar `Papeleta`, `ServicioVotacion.emitir_voto` o la máquina de estados.
- **Riesgo anotado para el comité (no se resuelve en esta historia):** una mesa con muy pocos votos
  (por ejemplo, 1) puede revelar cómo votó una persona si se sabe quién votó allí. Se propone discutir
  un umbral mínimo de votos por mesa o la agregación de mesas pequeñas en una historia futura.
