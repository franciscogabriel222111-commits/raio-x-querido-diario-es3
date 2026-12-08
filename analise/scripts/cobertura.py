"""Resumo de cobertura C0 (comandos) e C1 (branches) — Etapa 3.

Lê o JSON gerado pelo pytest-cov e emite uma tabela auditável. Como o
`coverage.py` não imprime C1 separadamente no relatório de terminal, os
números são lidos dos campos `percent_statements_covered` (C0) e
`percent_branches_covered` (C1) do próprio JSON.

Uso:

    cd querido_diario_raspadores
    uv run --with pytest-cov pytest tests/ \
        --cov=gazette --cov-branch \
        --cov-report=json:../../analise/out/coverage.json

    python3 ../analise/scripts/cobertura.py \
        --coverage ../../analise/out/coverage.json \
        --out ../../analise/out/cobertura.md
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--coverage", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--label", default="")
    args = parser.parse_args()

    data = json.loads(Path(args.coverage).read_text(encoding="utf-8"))
    totals = data["totals"]

    rows = []
    for path, info in data["files"].items():
        if "gazette" not in path.replace("\\", "/"):
            continue
        summary = info["summary"]
        rows.append(
            {
                "arquivo": path.replace("\\", "/").split("querido_diario_raspadores/")[-1],
                "stmts": summary["num_statements"],
                "c0": summary["percent_statements_covered"],
                "branches": summary["num_branches"],
                "c1": summary["percent_branches_covered"],
                "linhas_faltantes": summary["missing_lines"],
            }
        )
    rows.sort(key=lambda row: row["c0"])

    lines = [f"# Cobertura{' — ' + args.label if args.label else ''}", ""]
    lines.append("## Totais do pacote `gazette`")
    lines.append("")
    lines.append("| Métrica | Numerador | Denominador | Percentual |")
    lines.append("| --- | ---: | ---: | ---: |")
    lines.append(
        f"| C0 (comandos) | {totals['covered_lines']} | {totals['num_statements']} | "
        f"{totals['percent_statements_covered']:.2f}% |"
    )
    branches_covered = totals["num_branches"] - totals["missing_branches"]
    lines.append(
        f"| C1 (branches) | {branches_covered} | {totals['num_branches']} | "
        f"{totals['percent_branches_covered']:.2f}% |"
    )
    lines.append("")
    lines.append("## Arquivos com menor C0")
    lines.append("")
    lines.append("| Arquivo | C0 | C1 | Comandos | Branches |")
    lines.append("| --- | ---: | ---: | ---: | ---: |")
    for row in rows[:30]:
        lines.append(
            f"| {row['arquivo']} | {row['c0']:.1f}% | {row['c1']:.1f}% | "
            f"{row['stmts']} | {row['branches']} |"
        )
    lines.append("")
    Path(args.out).write_text("\n".join(lines), encoding="utf-8")

    print(
        f"C0={totals['percent_statements_covered']:.2f}% "
        f"C1={totals['percent_branches_covered']:.2f}% "
        f"({len(rows)} arquivos)"
    )


if __name__ == "__main__":
    main()
