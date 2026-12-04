"""Resumo do teste de mutação (bônus) a partir das sessões do cosmic-ray.

Uso:

    python3 analise/scripts/mutacao.py \
        --before /tmp/rx/mut/before/session.sqlite \
        --after  /tmp/rx/mut/after/session.sqlite  \
        --out    analise/out/mutacao.json
"""

from __future__ import annotations

import argparse
import json
import sqlite3
from collections import Counter


def summarize(path: str) -> dict:
    connection = sqlite3.connect(path)
    rows = connection.execute(
        """
        SELECT s.operator_name, s.definition_name, r.test_outcome
        FROM work_results r
        JOIN mutation_specs s ON s.job_id = r.job_id
        """
    ).fetchall()
    outcomes = Counter(outcome for _, _, outcome in rows)
    by_operator = Counter(
        operator for operator, _, outcome in rows if outcome == "SURVIVED"
    )
    survivors = [
        {"operador": operator, "definicao": definition}
        for operator, definition, outcome in rows
        if outcome == "SURVIVED"
    ]
    total = len(rows)
    killed = outcomes.get("KILLED", 0)
    return {
        "total": total,
        "mortos": killed,
        "sobreviventes": outcomes.get("SURVIVED", 0),
        "incompetentes": outcomes.get("INCOMPETENT", 0),
        "outros": {k: v for k, v in outcomes.items() if k not in ("KILLED", "SURVIVED")},
        "score": round(100 * killed / total, 2) if total else 0.0,
        "sobreviventes_por_operador": dict(by_operator.most_common()),
        "sobreviventes_detalhe": survivors,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--before", required=True)
    parser.add_argument("--after", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    result = {
        "antes": summarize(args.before),
        "depois": summarize(args.after),
    }
    with open(args.out, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2, ensure_ascii=False)
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "sobreviventes_detalhe"} for k, v in result.items()}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
