"""Compuertas de calidad de VotoEPIS para código asistido por IA (Lab 12, E1).

Uso (desde la raíz del repositorio):
    python calidad/verificar.py <modulo> [--pruebas RUTA]

Ejemplos:
    python calidad/verificar.py votacion.resultados_mesa
    python calidad/verificar.py votacion.servicio --pruebas tests/test_issue_02.py

<modulo> se escribe con puntos y se busca dentro de src/ o del paquete local borrador_ia/.
Si no se indica --pruebas, se usa tests/test_<ultimo_nombre>.py.
Use --json RUTA para guardar el resultado de un solo módulo.

Para la integración continua:
    python calidad/verificar.py --lista calidad/modulos.txt
verifica cada línea de la lista ("<modulo> [ruta de pruebas]"). Es un trinquete: los módulos
listados deben pasar las 8 compuertas; los que aún no pasan se registran
como deuda en docs/lab12/compuertas-linea-base.md hasta corregirlos.

Se ejecutan siete compuertas sobre el módulo y una de arquitectura sobre src/. El código de salida es 1 si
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
from dataclasses import asdict, dataclass
from importlib.util import find_spec
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SRC = RAIZ / "src"
APROBADAS = Path(__file__).resolve().parent / "dependencias_aprobadas.txt"

COBERTURA_MINIMA = 85
COMPLEJIDAD_MAXIMA = 10            # radon: rango B llega hasta 10
CONTRATOS_ESPERADOS = 3
LINT_IMPORTS = [sys.executable, "-c", "from importlinter.cli import lint_imports_command; lint_imports_command()"]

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
    valor: int | float | None = None


# ----------------------------------------------------------------------------- utilidades
def ruta_del_modulo(modulo: str) -> Path:
    partes = modulo.split(".")
    if not all(parte.isidentifier() for parte in partes):
        raise SystemExit(f"Nombre de módulo inválido: {modulo}")
    raiz = RAIZ if partes[0] == "borrador_ia" else SRC
    base = raiz.joinpath(*partes)
    for candidato in (base.with_suffix(".py"), base / "__init__.py"):
        if candidato.is_file():
            return candidato
    raise SystemExit(f"No existe el módulo {modulo} en {raiz.relative_to(RAIZ) / partes[0]}")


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
        env.pop("MODULO", None)
        if pruebas.is_file():
            # MODULO permite correr las pruebas de la historia contra un borrador (Paso 4 de la guía).
            # Con una carpeta completa no se fija: cambiaría el módulo que importan las pruebas de la HU.
            env["MODULO"] = modulo
        proc = ejecutar([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", str(pruebas),
                         f"--cov={archivo.parent}", "--cov-branch", f"--cov-report=json:{reporte}",
                         f"--junitxml={junit}"], env=env)
        pasan, fallan = contar_junit(junit)
        cobertura = leer_cobertura(reporte, archivo)
    pruebas_ok = proc.returncode == 0 and fallan == 0 and pasan > 0
    cob_ok = cobertura >= COBERTURA_MINIMA
    return [Resultado("Pruebas", pruebas_ok, f"{pasan} pasan, {fallan} fallan", pasan),
            Resultado("Cobertura", cob_ok, f"{cobertura:.2f} % (mínimo {COBERTURA_MINIMA} %)", cobertura)]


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
    if proc.returncode not in (0, 1) or not proc.stdout.strip():
        return Resultado("Ruff (estilo y errores)", False, f"error de ejecución (código {proc.returncode})")
    hallazgos = json.loads(proc.stdout or "[]")
    codigos = ", ".join(sorted({h["code"] or "?" for h in hallazgos}))
    detalle = f"{len(hallazgos)} hallazgo(s)" + (f": {codigos}" if hallazgos else "")
    return Resultado("Ruff (estilo y errores)", not hallazgos, detalle)


def compuerta_bandit(archivo: Path) -> Resultado:
    proc = ejecutar([sys.executable, "-m", "bandit", "-q", "-f", "json", str(archivo)])
    if proc.returncode not in (0, 1) or not proc.stdout.strip():
        return Resultado("Bandit (seguridad)", False, f"error de ejecución (código {proc.returncode})")
    informe = json.loads(proc.stdout)
    if informe.get("errors") or "results" not in informe:
        return Resultado("Bandit (seguridad)", False, "el archivo no pudo analizarse")
    hallazgos = informe["results"]
    if not hallazgos:
        return Resultado("Bandit (seguridad)", True, "sin hallazgos", 0)
    detalle = ", ".join(f"{h['test_id']} ({h['issue_severity']})" for h in hallazgos)
    return Resultado("Bandit (seguridad)", False, detalle, len(hallazgos))


def compuerta_radon(archivo: Path) -> Resultado:
    from radon.complexity import cc_rank, cc_visit

    bloques = cc_visit(archivo.read_text(encoding="utf-8"))
    if not bloques:
        return Resultado("Radon (complejidad)", True, "sin funciones", 0)
    peor = max(bloques, key=lambda b: b.complexity)
    rango = cc_rank(peor.complexity)
    ok = peor.complexity <= COMPLEJIDAD_MAXIMA
    return Resultado("Radon (complejidad)", ok, f"máximo {rango} (CC={peor.complexity}, {peor.name})", peor.complexity)


def compuerta_secretos(archivo: Path) -> Resultado:
    lineas = archivo.read_text(encoding="utf-8").splitlines()
    encontrados = [i for i, ln in enumerate(lineas, 1) if any(p.search(ln) for p in SECRETOS)]
    detalle = f"{len(encontrados)} posible(s) secreto(s)"
    if encontrados:
        detalle += " en líneas " + ", ".join(map(str, encontrados))
    return Resultado("Secretos en el código", not encontrados, detalle)


def compuerta_arquitectura() -> Resultado:
    nombre = "Contratos de arquitectura"
    proc = ejecutar([*LINT_IMPORTS, "--no-cache", "--no-logo"], env={**os.environ, "PYTHONPATH": str(SRC)})
    resumen = re.search(r"Contracts: (\d+) kept, (\d+) broken", proc.stdout)
    if resumen is None:
        mensaje = proc.stderr.strip() or proc.stdout.strip() or "lint-imports no devolvió un resumen"
        return Resultado(nombre, False, mensaje)
    aprobados, rotos = map(int, resumen.groups())
    ok = proc.returncode == 0 and rotos == 0 and aprobados >= CONTRATOS_ESPERADOS
    detalle = f"{aprobados}/{aprobados + rotos} contratos de src/ (mínimo {CONTRATOS_ESPERADOS})"
    return Resultado(nombre, ok, detalle, aprobados)


# ----------------------------------------------------------------------------- programa
def verificar(modulo: str, pruebas: Path | None = None, arquitectura: Resultado | None = None) -> list[Resultado]:
    archivo = ruta_del_modulo(modulo)
    pruebas = pruebas or RAIZ / "tests" / f"test_{modulo.split('.')[-1]}.py"
    resultados = [compuerta_dependencias(archivo)]
    resultados += compuerta_pruebas_y_cobertura(modulo, archivo, pruebas.resolve())
    resultados += [compuerta_ruff(archivo), compuerta_bandit(archivo),
                   compuerta_radon(archivo), compuerta_secretos(archivo), arquitectura or compuerta_arquitectura()]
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
    parser.add_argument("--json", type=Path, help="guardar el resultado de un solo módulo como JSON")
    args = parser.parse_args(argv)
    if not args.modulo and not args.lista:
        parser.error("indique un módulo o --lista")
    if args.lista and (args.modulo or args.json):
        parser.error("--lista se usa sin módulo y sin --json")
    faltan = [h for h in ("pytest", "ruff", "bandit", "radon") if not herramienta_disponible(h)]
    if find_spec("pytest_cov") is None:
        faltan.append("pytest-cov")
    if ejecutar([*LINT_IMPORTS, "--version"]).returncode != 0:
        faltan.append("import-linter")
    if faltan:
        print("Faltan herramientas: " + ", ".join(faltan)
              + ". Instale: pip install pytest pytest-cov ruff bandit radon import-linter")
        return 2
    objetivos = leer_lista(args.lista) if args.lista else [(args.modulo, args.pruebas)]
    arquitectura = compuerta_arquitectura()
    todo_ok = True
    for modulo, pruebas in objetivos:
        resultados = verificar(modulo, pruebas, arquitectura)
        imprimir(modulo, resultados)
        todo_ok &= all(r.aprobada for r in resultados)
        if args.json:
            informe = {"modulo": modulo, "aprobadas": sum(r.aprobada for r in resultados),
                       "total": len(resultados), "resultados": [asdict(r) for r in resultados]}
            args.json.write_text(json.dumps(informe, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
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
