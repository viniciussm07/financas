import re
from pathlib import Path

import pdfplumber

from .common import Transacao, parse_data_inter, parse_valor_brl

LINHA_TRANSACAO_RE = re.compile(
    r"^(\d{1,2} de [a-z]{3}\. \d{4})\s+(.+?)\s+([+-])\s+R\$\s*([\d.,]+)$",
    re.IGNORECASE,
)

IGNORAR_PREFIXOS = (
    "Valor e símbolo da moeda de origem:",
    "Valor em dólar americano:",
    "Cotação do dólar americano:",
    "Total CARTÃO",
)


def _extrair_linhas(pdf_path: Path) -> list[str]:
    linhas: list[str] = []
    with pdfplumber.open(pdf_path) as pdf:
        for pagina in pdf.pages:
            texto = pagina.extract_text() or ""
            linhas.extend(texto.splitlines())
    return linhas


def parse_inter_pdf(pdf_path: Path) -> list[Transacao]:
    transacoes: list[Transacao] = []
    dentro_despesas = False

    for linha in _extrair_linhas(pdf_path):
        linha = linha.strip()
        if not linha:
            continue

        if linha.startswith("Despesas da fatura"):
            dentro_despesas = True
            continue

        if not dentro_despesas:
            continue

        if linha.startswith("CARTÃO") or linha.startswith("Data Movimentação"):
            continue

        if linha.startswith(IGNORAR_PREFIXOS):
            continue

        if linha.startswith("Próxima fatura"):
            break

        match = LINHA_TRANSACAO_RE.match(linha)
        if not match:
            continue

        data_texto, descricao, sinal, valor_texto = match.groups()
        if sinal == "+":
            continue

        transacoes.append(
            Transacao(
                data=parse_data_inter(data_texto),
                descricao=descricao.strip(),
                valor=parse_valor_brl(sinal, valor_texto),
            )
        )

    if not transacoes:
        raise ValueError(f"Nenhuma transação encontrada em {pdf_path}")

    return transacoes
