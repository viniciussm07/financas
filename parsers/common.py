import csv
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

MESES = {
    "jan": 1,
    "fev": 2,
    "mar": 3,
    "abr": 4,
    "mai": 5,
    "jun": 6,
    "jul": 7,
    "ago": 8,
    "set": 9,
    "out": 10,
    "nov": 11,
    "dez": 12,
}

VALOR_RE = re.compile(r"^([+-]?)\s*R\$\s*([\d.,]+)$")


@dataclass
class Transacao:
    data: date
    descricao: str
    valor: float


def parse_valor_brl(sinal: str, valor_str: str) -> float:
    valor = float(valor_str.replace(".", "").replace(",", "."))
    if sinal == "-":
        return -valor
    if sinal == "+":
        return valor
    return valor


def parse_data_inter(texto: str) -> date:
    match = re.match(r"^(\d{1,2}) de ([a-z]{3})\. (\d{4})$", texto.strip(), re.IGNORECASE)
    if not match:
        raise ValueError(f"Data Inter inválida: {texto!r}")
    dia, mes_abrev, ano = match.groups()
    mes = MESES[mes_abrev.lower()]
    return date(int(ano), mes, int(dia))


def resolver_ano_bb(dia: int, mes: int, ano_base: int, data_referencia: date) -> int:
    candidato = date(ano_base, mes, dia)
    if candidato > data_referencia:
        return ano_base - 1
    return ano_base


def parse_data_bb(
    texto: str,
    ano_referencia: int | None = None,
    data_referencia: date | None = None,
) -> date:
    referencia = data_referencia or date.today()
    texto = texto.strip()
    match = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{2,4})$", texto)
    if match:
        dia, mes, ano = match.groups()
        ano_int = int(ano)
        if ano_int < 100:
            ano_int += 2000
        return date(ano_int, int(mes), int(dia))

    match = re.match(r"^(\d{1,2})/(\d{1,2})$", texto)
    if match:
        dia, mes = match.groups()
        ano_base = ano_referencia or referencia.year
        ano_int = resolver_ano_bb(int(dia), int(mes), ano_base, referencia)
        return date(ano_int, int(mes), int(dia))

    raise ValueError(f"Data BB inválida: {texto!r}")


def inferir_ano_referencia(caminho_pdf: Path) -> int | None:
    partes = caminho_pdf.parts
    for parte in reversed(partes):
        if re.fullmatch(r"\d{4}", parte):
            return int(parte)
    return None


def ordenar_transacoes(transacoes: list[Transacao]) -> list[Transacao]:
    return sorted(transacoes, key=lambda t: (t.data, t.descricao))


def escrever_csv(transacoes: list[Transacao], destino: Path) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    with destino.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo)
        escritor.writerow(["data", "descricao", "valor"])
        for transacao in ordenar_transacoes(transacoes):
            escritor.writerow(
                [
                    transacao.data.strftime("%Y/%m/%d"),
                    transacao.descricao,
                    f"{abs(transacao.valor):.2f}".replace(".", ","),
                ]
            )
