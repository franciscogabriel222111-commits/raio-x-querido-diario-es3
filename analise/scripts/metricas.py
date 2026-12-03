"""Métricas de projeto (Etapa 4) do Querido Diário - raspadores.

Calcula, para o pacote de produção `querido_diario_raspadores/gazette`:

  * LCOM  - Lack of Cohesion of Methods, definição de Chidamber & Kemerer (1994),
            também conhecida como LCOM2: max(P - Q, 0), em que
            P = pares de métodos que não compartilham nenhum atributo e
            Q = pares de métodos que compartilham ao menos um atributo.
            Também são emitidos LCOM1 (= P) e LCOM3 (Henderson-Sellers,
            normalizado) para permitir a comparação entre variantes.
  * CBO   - Coupling Between Objects (Chidamber & Kemerer): número de outras
            classes às quais a classe se acopla (herança, instanciação, tipo de
            parâmetro/retorno, chamadas e acesso a membros de classes).
  * CC    - Complexidade ciclomática de McCabe por método/função, calculada de
            forma independente da ferramenta (definição "clássica", contando
            apenas pontos de decisão de fluxo) e justaposta à saída do radon,
            que conta também operadores booleanos e expressões condicionais.

Uso (a partir da raiz do repositório do grupo):

    python3 analise/scripts/metricas.py \
        --src querido-diario/querido_diario_raspadores/gazette \
        --radon analise/radon_cc.json \
        --out analise/out

O arquivo `--radon` é produzido por:

    cd querido_diario_raspadores && uv run --with radon radon cc -s -a -j gazette

Nenhum resultado é "hardcoded": todos os números saem da AST dos arquivos.
"""

from __future__ import annotations

import argparse
import ast
import csv
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

# --------------------------------------------------------------------------- #
# Coleta de informações da AST
# --------------------------------------------------------------------------- #


def _attr_names(node: ast.AST) -> set[str]:
    """Nomes de atributos acessados como `self.x` dentro de `node`."""
    names: set[str] = set()
    for sub in ast.walk(node):
        if isinstance(sub, ast.Attribute) and isinstance(sub.value, ast.Name):
            if sub.value.id in ("self", "cls"):
                names.add(sub.attr)
    return names


def _declared_attributes(class_node: ast.ClassDef, methods: list[ast.FunctionDef]):
    """Atributos de instância: os atribuídos em qualquer método (ex.: self.x = ...)."""
    declared: set[str] = set()
    for method in methods:
        for sub in ast.walk(method):
            targets: list[ast.AST] = []
            if isinstance(sub, ast.Assign):
                targets = list(sub.targets)
            elif isinstance(sub, (ast.AnnAssign, ast.AugAssign)):
                targets = [sub.target]
            for target in targets:
                if isinstance(target, ast.Attribute) and isinstance(
                    target.value, ast.Name
                ):
                    if target.value.id in ("self", "cls"):
                        declared.add(target.attr)
    return declared


def lcom_ck(method_attrs: dict[str, set[str]]) -> dict[str, float | int]:
    """LCOM de Chidamber & Kemerer + variantes LCOM1 e LCOM3."""
    methods = list(method_attrs)
    n = len(methods)
    if n < 2:
        p = q = 0
        lcom = 0
        lcom3 = 0.0
    else:
        p = q = 0
        for i in range(n):
            for j in range(i + 1, n):
                if method_attrs[methods[i]] & method_attrs[methods[j]]:
                    q += 1
                else:
                    p += 1
        lcom = max(p - q, 0)
        attributes = set().union(*method_attrs.values()) if method_attrs else set()
        a = len(attributes)
        if a == 0:
            lcom3 = 0.0
        else:
            # Σ m_A / a: média de métodos que acessam cada atributo
            mean_access = sum(
                sum(1 for m in methods if attr in method_attrs[m])
                for attr in attributes
            ) / a
            lcom3 = (n - mean_access) / (1 - n)
    return {"lcom_ck": lcom, "lcom1_pairs": p, "lcom3": round(lcom3, 3)}


CBO_EXCLUDED = {
    "self",
    "cls",
    "None",
    "True",
    "False",
}


def _cbo_identifiers(node: ast.AST) -> set[str]:
    """Nomes candidatos a classe referenciados por `node`.

    Heurística documentada no relatório: identificadores CamelCase (iniciais
    maiúsculas, não totalmente maiúsculos, portanto não são constantes) em
    posições de tipo, herança, instanciação, chamada ou acesso qualificado
    (`modulo.Classe`). Constantes como `TERRITORY_ID`/`DAILY` são ignoradas.
    """
    names: set[str] = set()

    def add_identifier(ident: str) -> None:
        if ident in CBO_EXCLUDED or not ident:
            return
        if ident.isupper():  # constantes
            return
        if ident[0].isupper():
            names.add(ident)

    for sub in ast.walk(node):
        if isinstance(sub, ast.Name):
            add_identifier(sub.id)
        elif isinstance(sub, ast.Attribute):
            add_identifier(sub.attr)
        elif isinstance(sub, ast.arg) and sub.annotation is not None:
            for inner in ast.walk(sub.annotation):
                if isinstance(inner, (ast.Name, ast.Attribute)):
                    add_identifier(
                        inner.id if isinstance(inner, ast.Name) else inner.attr
                    )
        for field in ("returns", "annotation"):
            annotation = getattr(sub, field, None)
            if isinstance(annotation, ast.AST):
                for inner in ast.walk(annotation):
                    if isinstance(inner, (ast.Name, ast.Attribute)):
                        add_identifier(
                            inner.id if isinstance(inner, ast.Name) else inner.attr
                        )
    return names


BUILTIN_NAMES = set(dir(__builtins__)) | {
    "Exception",
    "ValueError",
    "TypeError",
    "KeyError",
    "RuntimeError",
    "StopIteration",
    "AttributeError",
    "AssertionError",
    "NotImplementedError",
    "BaseException",
    "property",
    "staticmethod",
    "classmethod",
    "super",
    "object",
}


def count_decisions(node: ast.AST, count_booleans: bool) -> int:
    """Número de pontos de decisão de McCabe dentro de `node`."""
    decisions = 0
    for sub in ast.walk(node):
        if isinstance(
            sub,
            (
                ast.If,
                ast.IfExp,
                ast.For,
                ast.AsyncFor,
                ast.While,
                ast.ExceptHandler,
                ast.comprehension,
                ast.Assert,
            ),
        ):
            if isinstance(sub, ast.comprehension):
                decisions += 1 + len(sub.ifs)
            elif isinstance(sub, ast.Assert) and not count_booleans:
                continue
            else:
                decisions += 1
        if count_booleans and isinstance(sub, ast.BoolOp):
            decisions += max(0, len(sub.values) - 1)
    # `elif` é representado como If dentro do orelse do If anterior: ast.walk já
    # o visita, portanto não há dupla contagem.
    return decisions


def analyze_file(path: Path, root: Path, radon: dict) -> tuple[list, list]:
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source)
    rel = str(path.relative_to(root.parent))
    radon_by_line = {}
    for entry in radon.get(rel, []) or radon.get(str(path), []):
        radon_by_line[entry["lineno"]] = (entry["name"], entry["complexity"])

    classes, functions = [], []

    def record_function(node: ast.FunctionDef | ast.AsyncFunctionDef, owner: str | None):
        cc_book = 1 + count_decisions(node, count_booleans=False)
        cc_book_bool = 1 + count_decisions(node, count_booleans=True)
        radon_entry = radon_by_line.get(node.lineno)
        classes_or_none = radon_entry[1] if radon_entry else None
        functions.append(
            {
                "arquivo": rel,
                "classe": owner or "",
                "metodo": node.name,
                "linha": node.lineno,
                "linhas": (node.end_lineno or node.lineno) - node.lineno + 1,
                "cc_livro": cc_book,
                "cc_livro_com_booleanos": cc_book_bool,
                "cc_radon": classes_or_none,
            }
        )

    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            methods = [
                n
                for n in node.body
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
            ]
            # `__init__` e demais dunders ficam fora do LCOM: eles tocam todos os
            # atributos por construção e inflariam artificialmente a coesão.
            measured = [m for m in methods if not (m.name.startswith("__") and m.name.endswith("__"))]
            if not measured:
                measured = methods
            method_attrs = {m.name: _attr_names(m) for m in measured}
            # Atributos considerados pelo LCOM: os efetivamente acessados via
            # self/cls em algum método medido.
            used_attributes = set().union(*method_attrs.values())
            cohesion = lcom_ck(method_attrs)
            cbo_names = _cbo_identifiers(node) - {node.name} - BUILTIN_NAMES
            classes.append(
                {
                    "arquivo": rel,
                    "classe": node.name,
                    "linhas": (node.end_lineno or node.lineno) - node.lineno + 1,
                    "n_metodos": len(measured),
                    "n_atributos": len(used_attributes),
                    **cohesion,
                    "cbo": len(cbo_names),
                    "cbo_classes": " ".join(sorted(cbo_names)),
                    "wmc": sum(
                        1 + count_decisions(m, count_booleans=False) for m in measured
                    ),
                }
            )
            for method in methods:
                record_function(method, node.name)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            record_function(node, None)

    return classes, functions


# --------------------------------------------------------------------------- #
# Relatório
# --------------------------------------------------------------------------- #


def pct(value: float) -> str:
    return f"{value * 100:.1f}%"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", required=True)
    parser.add_argument("--radon", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    root = Path(args.src).resolve()
    files = sorted(root.rglob("*.py"))
    radon = json.loads(Path(args.radon).read_text(encoding="utf-8"))
    # radon devolve caminhos relativos ao diretório em que foi executado
    # (querido_diario_raspadores), por isso normalizamos as chaves.
    normalized_radon = {}
    for key, value in radon.items():
        normalized_radon[key.replace("\\", "/")] = value

    all_classes, all_functions = [], []
    for path in files:
        classes, functions = analyze_file(path, root, normalized_radon)
        all_classes.extend(classes)
        all_functions.extend(functions)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    def write_csv(name, rows, fields):
        with (out / name).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    class_fields = [
        "arquivo",
        "classe",
        "linhas",
        "n_metodos",
        "n_atributos",
        "lcom_ck",
        "lcom1_pairs",
        "lcom3",
        "cbo",
        "cbo_classes",
        "wmc",
    ]
    function_fields = [
        "arquivo",
        "classe",
        "metodo",
        "linha",
        "linhas",
        "cc_livro",
        "cc_livro_com_booleanos",
        "cc_radon",
    ]
    write_csv("metricas_classes.csv", all_classes, class_fields)
    write_csv("metricas_metodos.csv", all_functions, function_fields)

    # ---------------- resumo ---------------- #
    lcom_values = [c["lcom_ck"] for c in all_classes]
    cbo_values = [c["cbo"] for c in all_classes]
    cc_values = [f["cc_livro"] for f in all_functions]
    cc_radon_values = [f["cc_radon"] for f in all_functions if f["cc_radon"]]
    matched = [f for f in all_functions if f["cc_radon"]]

    summary = {
        "arquivos_analisados": len(files),
        "classes": len(all_classes),
        "metodos_e_funcoes": len(all_functions),
        "lcom": {
            "media": round(statistics.mean(lcom_values), 3),
            "mediana": statistics.median(lcom_values),
            "max": max(lcom_values),
            "classes_lcom_maior_0": sum(1 for v in lcom_values if v > 0),
            "percentual_lcom_maior_0": pct(
                sum(1 for v in lcom_values if v > 0) / len(lcom_values)
            ),
            "classes_lcom_maior_1": sum(1 for v in lcom_values if v > 1),
        },
        "cbo": {
            "media": round(statistics.mean(cbo_values), 3),
            "mediana": statistics.median(cbo_values),
            "max": max(cbo_values),
            "classes_cbo_maior_5": sum(1 for v in cbo_values if v > 5),
            "classes_cbo_maior_10": sum(1 for v in cbo_values if v > 10),
        },
        "cc": {
            "media": round(statistics.mean(cc_values), 3),
            "mediana": statistics.median(cc_values),
            "max": max(cc_values),
            "metodos_cc_maior_10": sum(1 for v in cc_values if v > 10),
            "metodos_cc_maior_5": sum(1 for v in cc_values if v > 5),
            "distribuicao": dict(
                sorted(
                    Counter(
                        "1" if v == 1 else "2-5" if v <= 5 else "6-10" if v <= 10 else "11-20" if v <= 20 else ">20"
                        for v in cc_values
                    ).items()
                )
            ),
        },
        "cc_radon": {
            "metodos_comparados": len(matched),
            "media": round(statistics.mean(cc_radon_values), 3),
            "max": max(cc_radon_values),
            "metodos_cc_maior_10": sum(1 for v in cc_radon_values if v > 10),
            "iguais_ao_livro": sum(1 for f in matched if f["cc_radon"] == f["cc_livro"]),
            "radon_maior": sum(1 for f in matched if f["cc_radon"] > f["cc_livro"]),
            "radon_menor": sum(1 for f in matched if f["cc_radon"] < f["cc_livro"]),
        },
    }
    (out / "resumo_metricas.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # ---------------- tabelas markdown ---------------- #
    worst_lcom = sorted(all_classes, key=lambda c: (-c["lcom_ck"], -c["n_metodos"]))[:10]
    worst_cbo = sorted(all_classes, key=lambda c: (-c["cbo"], c["classe"]))[:10]
    worst_cc = sorted(all_functions, key=lambda f: -f["cc_livro"])[:15]

    lines = ["# Métricas de projeto (Etapa 4)", ""]
    lines.append(f"- Arquivos analisados: {summary['arquivos_analisados']}")
    lines.append(f"- Classes: {summary['classes']}")
    lines.append(f"- Métodos/funções: {summary['metodos_e_funcoes']}")
    lines.append("")
    lines.append("## LCOM (Chidamber & Kemerer)")
    lines.append("")
    for key, value in summary["lcom"].items():
        lines.append(f"- {key}: {value}")
    lines.append("")
    lines.append("### 10 classes com maior LCOM")
    lines.append("")
    lines.append("| Classe | Arquivo | Métodos | Atributos | LCOM | LCOM1 (P) | LCOM3 |")
    lines.append("| --- | --- | ---: | ---: | ---: | ---: | ---: |")
    for c in worst_lcom:
        lines.append(
            f"| {c['classe']} | {c['arquivo']} | {c['n_metodos']} | {c['n_atributos']} | "
            f"{c['lcom_ck']} | {c['lcom1_pairs']} | {c['lcom3']} |"
        )
    lines.append("")
    lines.append("## CBO (Chidamber & Kemerer)")
    lines.append("")
    for key, value in summary["cbo"].items():
        lines.append(f"- {key}: {value}")
    lines.append("")
    lines.append("### 10 classes com maior CBO")
    lines.append("")
    lines.append("| Classe | Arquivo | CBO | Classes acopladas |")
    lines.append("| --- | --- | ---: | --- |")
    for c in worst_cbo:
        lines.append(
            f"| {c['classe']} | {c['arquivo']} | {c['cbo']} | {c['cbo_classes']} |"
        )
    lines.append("")
    lines.append("## Complexidade ciclomática (McCabe)")
    lines.append("")
    for key, value in summary["cc"].items():
        lines.append(f"- {key}: {value}")
    lines.append("")
    lines.append("### Comparação com o radon")
    lines.append("")
    for key, value in summary["cc_radon"].items():
        lines.append(f"- {key}: {value}")
    lines.append("")
    lines.append("### 15 métodos com maior CC (definição clássica)")
    lines.append("")
    lines.append("| Método | Classe | Arquivo | Linha | CC (livro) | CC com booleanos | CC (radon) |")
    lines.append("| --- | --- | --- | ---: | ---: | ---: | ---: |")
    for f in worst_cc:
        lines.append(
            f"| {f['metodo']} | {f['classe']} | {f['arquivo']} | {f['linha']} | "
            f"{f['cc_livro']} | {f['cc_livro_com_booleanos']} | {f['cc_radon']} |"
        )
    lines.append("")
    (out / "metricas.md").write_text("\n".join(lines), encoding="utf-8")

    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
