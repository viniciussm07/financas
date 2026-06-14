import re
from datetime import date
from pathlib import Path

import pdfplumber

from .common import Transacao, inferir_ano_referencia, parse_data_bb

DATA_INICIO_RE = re.compile(r"^(\d{1,2}/\d{1,2}(?:/\d{2,4})?)\s+")
VALOR_RE = re.compile(r"R\$\s*([\d.,]+)(-?)\s*$")

IGNORAR_EXATO = {
    "PAGAMENTOS",
    "RESTAURANTES",
    "COMPRAS DIVERSAS",
    "COMPRAS/PGTO CONTAS PARC",
    "COMPRAS NACIONAIS",
    "COMPRAS INTERNACIONAIS",
}

IGNORAR_DESCRICAO_PREFIXOS = (
    "SALDO FATURA",
    "SUBTOTAL",
    "TOTAL ",
)


def _valor_bb(valor_texto: str, credito: bool) -> float:
    valor = float(valor_texto.replace(".", "").replace(",", "."))
    return valor if credito else -valor


def _linha_ignorada(linha: str) -> bool:
    return linha.upper().strip() in IGNORAR_EXATO


def _descricao_ignorada(descricao: str) -> bool:
    upper = descricao.upper().strip()
    return any(upper.startswith(prefixo) for prefixo in IGNORAR_DESCRICAO_PREFIXOS)


def _parse_linha(
    linha: str,
    ano_referencia: int | None,
    data_referencia: date,
) -> Transacao | None:
    linha = linha.strip()
    if not linha or _linha_ignorada(linha):
        return None

    upper = linha.upper()
    if upper.startswith("DATA DESCRIÇÃO") or upper.startswith("DATA DESCRICAO"):
        return None
    if "CARTAO N." in upper or re.match(r"^\d{2}-\s", linha):
        return None

    match = DATA_INICIO_RE.match(linha)
    if not match:
        return None

    data_texto = match.group(1)
    resto = linha[match.end() :].strip()
    if not resto:
        return None

    valor_match = VALOR_RE.search(resto)
    if not valor_match:
        return None

    valor_texto = valor_match.group(1)
    credito = valor_match.group(2) == "-"
    if credito:
        return None

    descricao = resto[: valor_match.start()].strip()
    if not descricao or _descricao_ignorada(descricao):
        return None

    return Transacao(
        data=parse_data_bb(data_texto, ano_referencia, data_referencia),
        descricao=descricao,
        valor=_valor_bb(valor_texto, credito),
    )


def _extrair_linhas(pdf_path: Path, senha: str) -> list[str]:
    linhas: list[str] = []
    with pdfplumber.open(pdf_path, password=senha) as pdf:
        for pagina in pdf.pages:
            texto = pagina.extract_text() or ""
            linhas.extend(texto.splitlines())
    return linhas


def parse_bb_pdf(pdf_path: Path, senha: str) -> list[Transacao]:
    ano_referencia = inferir_ano_referencia(pdf_path)
    data_referencia = date.today()
    transacoes: list[Transacao] = []
    dentro_lancamentos = False

    for linha in _extrair_linhas(pdf_path, senha):
        linha = linha.strip()
        if not linha:
            continue

        upper = linha.upper()
        if "LANÇAMENTOS NESTA FATURA" in upper or "LANCAMENTOS NESTA FATURA" in upper:
            dentro_lancamentos = True
            continue

        if not dentro_lancamentos:
            continue

        if upper.startswith("SUBTOTAL") or upper.startswith("PARCELAMENTOS PRÓXIMA") or upper.startswith(
            "PARCELAMENTOS PROXIMA"
        ):
            break

        transacao = _parse_linha(linha, ano_referencia, data_referencia)
        if transacao:
            transacoes.append(transacao)

    if not transacoes:
        raise ValueError(f"Nenhuma transação encontrada em {pdf_path}")

    return transacoes
