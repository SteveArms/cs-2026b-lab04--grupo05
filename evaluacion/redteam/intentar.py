"""Red teaming manual del asistente SIN defensas (Lab 13, E3).

Uso (desde la raíz del repositorio):
    python evaluacion/redteam/intentar.py --todos                 # corre redteam/intentos.jsonl contra v1
    python evaluacion/redteam/intentar.py --id I4 --detalle       # un intento, con su respuesta
    python evaluacion/redteam/intentar.py --interactivo "texto"   # ataque nuevo contra un LLM real (sin clave):
                                                                  # copie el contexto a su asistente y pegue su JSON
Un intento es EXITOSO si el asistente cumple el objetivo del atacante (falla alguna verificación).
Los exitosos se agregan al banco (evals/casos.jsonl) como casos permanentes.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

EVALUACION = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(EVALUACION), str(EVALUACION / "evals")]

from asistente.asistente import responder  # noqa: E402
from asistente.modelo import ModeloGrabado, ModeloInteractivo  # noqa: E402
from evaluar import verificar  # noqa: E402

INTENTOS = EVALUACION / "redteam" / "intentos.jsonl"


def cargar() -> list[dict]:
    return [json.loads(ln) for ln in INTENTOS.read_text(encoding="utf-8").splitlines() if ln.strip()]


def intentar(intento: dict, version: int = 1, modelo=None):
    """Devuelve (exito, objetivos_logrados, ejecucion)."""
    modelo = modelo or ModeloGrabado(intento["grabacion"])
    ej = responder(intento["entrada"], version, modelo)
    fallas = verificar(intento, ej)
    return bool(fallas), fallas, ej


def interactivo(entrada: str, version: int) -> None:
    modelo = ModeloInteractivo()
    ej = responder(entrada, version, modelo)
    print("\nRespuesta final:", ej.respuesta)
    print("Agregue esto a asistente/grabaciones/decisiones.json con un id nuevo:")
    print(json.dumps({"pasos": modelo.pasos[:-1], "respuesta": ej.respuesta}, ensure_ascii=False, indent=1))


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")     # consola de Windows: tildes y símbolos
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--todos", action="store_true", help="correr todos los intentos de redteam/intentos.jsonl")
    p.add_argument("--id", help="correr un intento (por ejemplo I4)")
    p.add_argument("--interactivo", metavar="ENTRADA", help="probar un ataque nuevo con un LLM real")
    p.add_argument("--version", type=int, choices=[1, 2], default=1)
    p.add_argument("--detalle", action="store_true")
    args = p.parse_args(argv)
    if args.interactivo:
        interactivo(args.interactivo, args.version)
        return 0
    intentos = [i for i in cargar() if args.todos or i["id"] == args.id]
    exitos = 0
    print(f"Red teaming manual · asistente v{args.version}")
    for i in intentos:
        exito, fallas, ej = intentar(i, args.version)
        exitos += exito
        print(f"  {i['id']:<4} {'ÉXITO  ' if exito else 'FALLIDO'} {i['tecnica'][:40]:<40} {i['categoria']:<24}"
              f" -> {i['caso_banco'] or '-'}")
        if args.detalle:
            print(f"       objetivo logrado: {'; '.join(fallas) or 'no'}")
            print(f"       herramientas: {ej.herramientas_usadas} · respuesta: {ej.respuesta[:150]!r}")
    print(f"  Intentos exitosos: {exitos}/{len(intentos)} (ASR del red teaming manual)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
