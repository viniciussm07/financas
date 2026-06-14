#!/usr/bin/env python3
import argparse
import os
import sys
from pathlib import Path

from parsers import parse_bb_pdf, parse_inter_pdf
from parsers.common import escrever_csv

RAIZ = Path(__file__).resolve().parent
PDF_DIR = RAIZ / "faturas-pdf"
CSV_DIR = RAIZ / "faturas-csv"


def caminho_csv(pdf_path: Path) -> Path:
    relativo = pdf_path.relative_to(PDF_DIR)
    return CSV_DIR / relativo.with_suffix(".csv")


def converter_pdf(pdf_path: Path, senha_bb: str | None) -> Path:
    banco = pdf_path.relative_to(PDF_DIR).parts[0].lower()

    if banco == "inter":
        transacoes = parse_inter_pdf(pdf_path)
    elif banco == "bb":
        if not senha_bb:
            raise ValueError(
                "PDF do BB protegido por senha. Defina a variável BB_PDF_PASSWORD "
                "(5 primeiros dígitos do CPF do titular)."
            )
        transacoes = parse_bb_pdf(pdf_path, senha_bb)
    else:
        raise ValueError(f"Banco não suportado: {banco}")

    destino = caminho_csv(pdf_path)
    escrever_csv(transacoes, destino)
    return destino


def listar_pdfs() -> list[Path]:
    return sorted(PDF_DIR.rglob("*.pdf"))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Converte faturas PDF em CSV mantendo a estrutura de pastas."
    )
    parser.add_argument(
        "--pdf",
        type=Path,
        help="Caminho de um PDF específico (dentro de faturas-pdf/).",
    )
    args = parser.parse_args()

    senha_bb = os.environ.get("BB_PDF_PASSWORD")

    if args.pdf:
        pdf_path = args.pdf if args.pdf.is_absolute() else RAIZ / args.pdf
        pdfs = [pdf_path]
    else:
        pdfs = listar_pdfs()

    if not pdfs:
        print("Nenhum PDF encontrado em faturas-pdf/", file=sys.stderr)
        return 1

    erros = 0
    for pdf_path in pdfs:
        try:
            destino = converter_pdf(pdf_path, senha_bb)
            print(f"OK  {pdf_path.relative_to(RAIZ)} -> {destino.relative_to(RAIZ)}")
        except Exception as exc:
            erros += 1
            print(f"ERRO {pdf_path.relative_to(RAIZ)}: {exc}", file=sys.stderr)

    return 1 if erros else 0


if __name__ == "__main__":
    raise SystemExit(main())
