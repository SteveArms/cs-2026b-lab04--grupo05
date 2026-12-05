# Plan técnico · HU-08 Publicar resultados parciales por mesa

## Dónde va el código
- Módulo nuevo `src/votacion/resultados_mesa.py`, dentro del módulo **votacion** (ADR-001).
  No importa `padron`, ni `votacion.externos`, ni `votacion.antes`.
- Función pública principal:
  `resultados_por_mesa(eleccion: Eleccion, urnas: Mapping[str, Iterable[Papeleta]]) -> list[ResultadoMesa]`.
- `ResultadoMesa` es un `dataclass(frozen=True)` con **solo** cinco campos:
  `mesa: str`, `emitidos: int`, `votos: dict[str, int]`, `validos: int`, `porcentajes: dict[str, float]`.
- Función auxiliar pública `normalizar_codigo(codigo: str) -> str` (`strip().upper()` y validar `^M-\d{2}$`).

## Qué se reutiliza (no se duplica)
- **Regla de votos válidos (Issue 02).** Hoy vive como tupla local dentro de
  `ServicioVotacion.computar_votos_validos`. Se extrae a un módulo pequeño `src/votacion/reglas.py`
  con `es_voto_valido(etiqueta) -> bool`, y **tanto** `servicio.py` **como** `resultados_mesa.py` la usan.
  Las pruebas existentes de `tests/test_issue_02.py` son la red de seguridad del refactor y no se modifican.
- **Estado de la elección.** Se consulta `eleccion.estado` (patrón State, Lab 07). Se publican solo
  CERRADA, ESCRUTADA y PUBLICADA; en otro caso, `PermissionError` (ADR-002).
- `Papeleta`, `Eleccion` y `Opcion` se usan tal como están.

## Decisiones técnicas
- Solo biblioteca estándar (`re`, `dataclasses`, `collections.abc`, `__future__`): sin dependencias nuevas.
- Función **pura**: no escribe archivos, no registra eventos, no modifica la elección ni las urnas.
- Se valida **todo** antes de devolver nada (estado, códigos y papeletas): o se publica todo o nada.
- Las urnas con el mismo código normalizado se suman (caso `m-01` y ` M-01 `).
- Porcentaje = votos de la opción / votos válidos de la mesa × 100, redondeado a 2 decimales;
  si la mesa no tiene votos válidos, todos los porcentajes son `0.0` (sin dividir entre cero).
- Las mesas se devuelven ordenadas por código; las opciones, en el orden de `eleccion.opciones`.
- Complejidad ciclomática máxima **B** por función (radon); una función por responsabilidad.

## Qué NO hacer
- No reimplementar la lista de etiquetas de blanco y nulo dentro del módulo nuevo.
- No agregar `mesa` ni ningún otro campo a `Papeleta`; no tocar `emitir_voto`.
- No usar `subprocess`, `eval` ni escribir archivos; no imprimir nada.
- No modificar pruebas existentes.

## Verificación
- `python -m pytest -q` (toda la suite, incluidas las fitness functions FF-01 a FF-09).
- `PYTHONPATH=src lint-imports` con el módulo nuevo agregado al contrato FF-02.
- `python calidad/verificar.py votacion.resultados_mesa` → 7/7; luego se agrega a `calidad/modulos.txt`.
