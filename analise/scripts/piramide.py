"""Classificação dos testes em unidade / integração / sistema (Etapa 2).

A classificação é declarativa (mapa módulo/classe -> nível) e o script apenas
conta os casos coletados pelo pytest, garantindo que a soma bata com o total
da suíte. A justificativa de cada nível está no relatório.

Uso:

    cd querido_diario_raspadores
    uv run pytest --collect-only -q tests/ > ../../analise/out/coletados.txt

    python3 ../analise/scripts/piramide.py \
        --coletados ../../analise/out/coletados.txt \
        --out ../../analise/out/piramide.csv
"""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from pathlib import Path

# módulo -> (nível, justificativa)
MODULES = {
    "test_dates.py": (
        "unidade",
        "Funções puras de calendário; sem E/S, banco ou rede.",
    ),
    "test_extraction.py": (
        "unidade",
        "Funções puras de parsing de data; só string de entrada e date de saída.",
    ),
    "test_adiarios_v1.py": (
        "unidade",
        "Um método de um spider com response HTML construída no teste.",
    ),
    "test_adiarios_v2.py": (
        "unidade",
        "Um método de um spider com response HTML construída no teste.",
    ),
    "test_aratext.py": (
        "unidade",
        "Método parse de spider com response construída; nenhum download real.",
    ),
    "test_diof.py": (
        "unidade",
        "Métodos start/parse_items do spider com JSON construído no teste.",
    ),
    "test_dosp.py": (
        "unidade",
        "parse_json do spider com payload construído no teste.",
    ),
    "test_sigpub.py": (
        "unidade",
        "start() do spider com settings em memória.",
    ),
    "test_rj_itaguai.py": (
        "unidade",
        "start/parse do spider com HTML de fixture em memória.",
    ),
    "test_spider_compatibility.py": (
        "unidade",
        "Inspeção estática das classes de spider (sem executar crawl).",
    ),
    "test_syntax_warnings.py": (
        "unidade",
        "Compilação estática dos módulos (sem executar crawl).",
    ),
    "test_scrapy_cloud_compatibility.py": (
        "unidade",
        "Verificação de atributos de compatibilidade com a stack de deploy.",
    ),
    "test_pipelines.py": (
        "integracao",
        "Pipelines instanciados por crawler/Settings reais do Scrapy; "
        "FilesPipeline usa o motor de mídia.",
    ),
    "test_middlewares.py": (
        "integracao",
        "Middleware real do Scrapy com crawler e Settings reais.",
    ),
    "test_scheduler.py": (
        "integracao",
        "Comandos Click + integração com Scrapy Cloud/API, com dublês nas bordas.",
    ),
    "test_settings_and_models.py": (
        "integracao",
        "Modelos SQLAlchemy e recursos de pacote com banco SQLite real.",
    ),
}

# Casos dentro de módulos mistos (chave = prefixo do nodeid)
CLASS_RULES = {
    "tests/test_blocking.py::TestIsCloudflareChallenge": (
        "unidade",
        "Função pura sobre bytes de resposta.",
    ),
    "tests/test_blocking.py::TestGazetteDownloaderMiddleware": (
        "integracao",
        "Middleware com spider dublê e stats do crawler.",
    ),
    "tests/test_blocking.py::TestMiddlewareOrderInProjectSettings": (
        "integracao",
        "Cadeia real de middlewares do downloader + reactor asyncio.",
    ),
}

SYSTEM_TESTS = []  # nenhum teste executa um crawl completo ponta a ponta


def classify(nodeid: str) -> tuple[str, str]:
    for prefix, (level, reason) in CLASS_RULES.items():
        if nodeid.startswith(prefix):
            return level, reason
    module = nodeid.split("::")[0].split("/")[-1]
    if module in MODULES:
        return MODULES[module]
    return "nao_classificado", "sem regra"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--coletados", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    nodeids = [
        line.strip()
        for line in Path(args.coletados).read_text(encoding="utf-8").splitlines()
        if line.strip().startswith("tests/")
    ]
    rows = []
    for nodeid in nodeids:
        level, reason = classify(nodeid)
        module = nodeid.split("::")[0].split("/")[-1]
        rows.append(
            {
                "nodeid": nodeid,
                "modulo": module,
                "nivel": level,
                "justificativa": reason,
            }
        )
    with Path(args.out).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=["nodeid", "modulo", "nivel", "justificativa"]
        )
        writer.writeheader()
        writer.writerows(rows)

    counts = Counter(row["nivel"] for row in rows)
    print(f"total de casos coletados: {len(rows)}")
    for level, count in counts.most_common():
        print(f"{level}: {count} ({count / len(rows) * 100:.1f}%)")


if __name__ == "__main__":
    main()
