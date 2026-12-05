# CLAUDE.md

Las reglas del proyecto para asistentes de código están en [AGENTS.md](AGENTS.md): léelo completo
antes de cualquier tarea y síguelo. Este archivo solo agrega lo propio de Claude Code.

@AGENTS.md

## Específico de Claude Code
- Usa el comando del equipo `/implementar-tarea <hu> <tarea>` (`.claude/commands/implementar-tarea.md`).
- Antes de dar por terminada una tarea, ejecuta `python -m pytest -q` y `python calidad/verificar.py <modulo>`
  y pega la salida en el resumen.
- No hagas `git push` ni abras Pull Requests: eso lo hace un integrante del equipo.
