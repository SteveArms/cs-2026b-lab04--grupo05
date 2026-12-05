"""Compuertas de calidad de VotoEPIS para código asistido por IA (Lab 12, E1).

Uso (desde la raíz del repositorio):
    python calidad/verificar.py <modulo> [--pruebas RUTA]

Ejemplos:
    python calidad/verificar.py votacion.resultados_mesa
    python calidad/verificar.py votacion.servicio --pruebas tests/test_issue_02.py

<modulo> se escribe con puntos y se busca dentro de src/ (pytest.ini: pythonpath = src .).
Si no se indica --pruebas, se usa tests/test_<ultimo_nombre>.py.

Para la integración continua:
    python calidad/verificar.py --lista calidad/modulos.txt
verifica cada línea de la lista ("<modulo> [ruta de pruebas]"). Es un trinquete: los módulos
listados ya pasan las 7 compuertas y no pueden empeorar; los que aún no pasan se registran
como deuda en docs/lab12/compuertas-linea-base.md hasta corregirlos.

Se ejecutan siete compuertas sobre el archivo del módulo. El código de salida es 1 si
alguna falla, para que la integración continua bloquee el Pull Request.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
# subprocess solo ejecuta pytest/ruff/bandit con listas de argumentos fijas (nunca shell=True).
import subprocess  # nosec B404
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SRC = RAIZ / "src"
APROBADAS = Path(__file__).resolve().parent / "dependencias_aprobadas.txt"

COBERTURA_MINIMA = 85
COMPLEJIDAD_MAXIMA = 10            # radon: rango B llega hasta 10
RANGOS = "ABCDEF"

# Patrones de secretos: asignaciones a nombres sensibles con un literal, y formatos de claves conocidas.
SECRETOS = [
    re.compile(r"""(?i)\b(api[_-]?key|secret|token|password|passwd|contrase(n|ñ)a|clave)\w*\s*[:=]\s*['"][^'"\s]{8,}['"]"""),
    re.compile(r"\b(sk|pk)-[A-Za-z0-9_-]{20,}\b"),            # claves estilo OpenAI/Anthropic/Stripe
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),             # tokens de GitHub
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),                       # AWS access key
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
]


@dataclass
class Resultado:
    nombre: str
    aprobada: bool
    detalle: str


# ----------------------------------------------------------------------------- utilidades
def ruta_del_modulo(modulo: str) -> Path:
    base = SRC.joinpath(*modulo.split("."))
    for candidato in (base.with_suffix(".py"), base / "__init__.py"):
        if candidato.exists():
            return candidato
    raise SystemExit(f"No existe el módulo {modulo} dentro de src/ (¿nombre con puntos?)")


def ejecutar(args: list[str], env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(args, cwd=RAIZ, capture_output=True, text=True, env=env)  # noqa: S603  # nosec B603


def herramienta_disponible(nombre: str) -> bool:
    return ejecutar([sys.executable, "-m", nombre, "--version"]).returncode == 0


def leer_aprobadas() -> set[str]:
    lineas = APROBADAS.read_text(encoding="utf-8").splitlines()
    return {ln.split("#")[0].strip() for ln in lineas if ln.split("#")[0].strip()}


# ----------------------------------------------------------------------------- compuertas
def compuerta_dependencias(archivo: Path) -> Resultado:
    arbol = ast.parse(archivo.read_text(encoding="utf-8"))
    importados: set[str] = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            importados.update(a.name.split(".")[0] for a in nodo.names)
        elif isinstance(nodo, ast.ImportFrom) and nodo.level == 0 and nodo.module:
            importados.add(nodo.module.split(".")[0])
    no_aprobadas = sorted(importados - leer_aprobadas())
    if no_aprobadas:
        return Resultado("Dependencias aprobadas", False, "no aprobadas: " + ", ".join(no_aprobadas))
    return Resultado("Dependencias aprobadas", True, f"{len(importados)} importaciones aprobadas")


def compuerta_pruebas_y_cobertura(modulo: str, archivo: Path, pruebas: Path) -> list[Resultado]:
    if not pruebas.exists():
        return [Resultado("Pruebas", False, f"no existe {pruebas.relative_to(RAIZ)}"),
                Resultado("Cobertura", False, "sin pruebas no hay cobertura")]
    with tempfile.TemporaryDirectory() as tmp:
        reporte = Path(tmp) / "cobertura.json"
        junit = Path(tmp) / "junit.xml"
        env = {**os.environ, "COVERAGE_FILE": str(Path(tmp) / ".coverage")}
        if pruebas.is_file():
            # MODULO permite correr las pruebas de la historia contra un borrador (Paso 4 de la guía).
            # Con una carpeta completa no se fija: cambiaría el módulo que importan las pruebas de la HU.
            env["MODULO"] = modulo
        ejecutar([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", str(pruebas),
                  f"--cov={archivo.parent}", "--cov-branch", f"--cov-report=json:{reporte}",
                  f"--junitxml={junit}"], env=env)
        pasan, fallan = contar_junit(junit)
        cobertura = leer_cobertura(reporte, archivo)
    pruebas_ok = fallan == 0 and pasan > 0
    cob_ok = cobertura >= COBERTURA_MINIMA
    return [Resultado("Pruebas", pruebas_ok, f"{pasan} pasan, {fallan} fallan"),
            Resultado("Cobertura", cob_ok, f"{cobertura:.0f} % (mínimo {COBERTURA_MINIMA} %)")]


def contar_junit(junit: Path) -> tuple[int, int]:
    if not junit.exists():
        return 0, 1
    # El XML lo genera pytest localmente en una carpeta temporal: no es una entrada externa.
    import xml.etree.ElementTree as ET  # nosec B405

    raiz = ET.parse(junit).getroot()  # noqa: S314  # nosec B314
    suites = [raiz] if raiz.tag == "testsuite" else list(raiz.iter("testsuite"))

    def total(attr: str) -> int:
        return sum(int(s.get(attr, 0)) for s in suites)

    fallan = total("failures") + total("errors")
    return total("tests") - fallan - total("skipped"), fallan


def leer_cobertura(reporte: Path, archivo: Path) -> float:
    if not reporte.exists():
        return 0.0
    datos = json.loads(reporte.read_text(encoding="utf-8"))
    for nombre, info in datos.get("files", {}).items():
        if Path(nombre).resolve() == archivo.resolve():
            return float(info["summary"]["percent_covered"])
    return 0.0


def compuerta_ruff(archivo: Path) -> Resultado:
    proc = ejecutar([sys.executable, "-m", "ruff", "check", "--output-format", "json", str(archivo)])
    hallazgos = json.loads(proc.stdout or "[]")
    codigos = ", ".join(sorted({h["code"] or "?" for h in hallazgos}))
    detalle = f"{len(hallazgos)} hallazgo(s)" + (f": {codigos}" if hallazgos else "")
    return Resultado("Ruff (estilo y errores)", not hallazgos, detalle)


def compuerta_bandit(archivo: Path) -> Resultado:
    proc = ejecutar([sys.executable, "-m", "bandit", "-q", "-f", "json", str(archivo)])
    hallazgos = json.loads(proc.stdout or "{}").get("results", [])
    if not hallazgos:
        return Resultado("Bandit (seguridad)", True, "sin hallazgos")
    detalle = ", ".join(f"{h['test_id']} ({h['issue_severity']})" for h in hallazgos)
    return Resultado("Bandit (seguridad)", False, detalle)


def compuerta_radon(archivo: Path) -> Resultado:
    from radon.complexity import cc_rank, cc_visit

    bloques = cc_visit(archivo.read_text(encoding="utf-8"))
    if not bloques:
        return Resultado("Radon (complejidad)", True, "sin funciones")
    peor = max(bloques, key=lambda b: b.complexity)
    rango = cc_rank(peor.complexity)
    ok = peor.complexity <= COMPLEJIDAD_MAXIMA
    return Resultado("Radon (complejidad)", ok, f"máximo {rango} (CC={peor.complexity}, {peor.name})")


def compuerta_secretos(archivo: Path) -> Resultado:
    lineas = archivo.read_text(encoding="utf-8").splitlines()
    encontrados = [i for i, ln in enumerate(lineas, 1) if any(p.search(ln) for p in SECRETOS)]
    detalle = f"{len(encontrados)} posible(s) secreto(s)"
    if encontrados:
        detalle += " en líneas " + ", ".join(map(str, encontrados))
    return Resultado("Secretos en el código", not encontrados, detalle)


# ----------------------------------------------------------------------------- programa
def verificar(modulo: str, pruebas: Path | None = None) -> list[Resultado]:
    archivo = ruta_del_modulo(modulo)
    pruebas = pruebas or RAIZ / "tests" / f"test_{modulo.split('.')[-1]}.py"
    resultados = [compuerta_dependencias(archivo)]
    resultados += compuerta_pruebas_y_cobertura(modulo, archivo, pruebas.resolve())
    resultados += [compuerta_ruff(archivo), compuerta_bandit(archivo),
                   compuerta_radon(archivo), compuerta_secretos(archivo)]
    return resultados


def imprimir(modulo: str, resultados: list[Resultado]) -> None:
    print(f"Compuertas de calidad · {modulo}")
    for r in resultados:
        print(f"  [{'PASA' if r.aprobada else 'FALLA'}] {r.nombre:<26} {r.detalle}")
    aprobadas = sum(r.aprobada for r in resultados)
    print(f"  Resultado: {aprobadas}/{len(resultados)} compuertas aprobadas")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("modulo", nargs="?", help="módulo con puntos, p. ej. votacion.resultados_mesa")
    parser.add_argument("--pruebas", type=Path,
                        help="archivo o carpeta de pruebas (por defecto tests/test_<modulo>.py)")
    parser.add_argument("--lista", type=Path, help="archivo con un módulo por línea: <modulo> [pruebas]")
    args = parser.parse_args(argv)
    if not args.modulo and not args.lista:
        parser.error("indique un módulo o --lista")
    faltan = [h for h in ("pytest", "ruff", "bandit", "radon") if not herramienta_disponible(h)]
    if faltan:
        print("Faltan herramientas: " + ", ".join(faltan)
              + ". Instale: pip install pytest pytest-cov ruff bandit radon")
        return 2
    objetivos = leer_lista(args.lista) if args.lista else [(args.modulo, args.pruebas)]
    todo_ok = True
    for modulo, pruebas in objetivos:
        resultados = verificar(modulo, pruebas)
        imprimir(modulo, resultados)
        todo_ok &= all(r.aprobada for r in resultados)
    return 0 if todo_ok else 1


def leer_lista(lista: Path) -> list[tuple[str, Path | None]]:
    objetivos = []
    for linea in lista.read_text(encoding="utf-8").splitlines():
        partes = linea.split("#")[0].split()
        if partes:
            objetivos.append((partes[0], RAIZ / partes[1] if len(partes) > 1 else None))
    return objetivos


if __name__ == "__main__":
    sys.exit(main())
