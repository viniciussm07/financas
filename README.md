# Conversor de faturas PDF para CSV

Converte faturas de cartão em PDF para CSV, preservando a estrutura de pastas de `faturas-pdf/` em `faturas-csv/`.

## Pré-requisitos

- Python 3.10 ou superior

## Configuração

Crie e ative o ambiente virtual:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Instale as dependências pelo PyPI público:

```bash
pip install -r requirements.txt --index-url https://pypi.org/simple/
```

## Senha do PDF do Banco do Brasil

Faturas Ourocard do BB vêm protegidas por senha: os **5 primeiros dígitos do CPF** do titular do cartão.

Defina a variável de ambiente antes de converter:

```bash
export BB_PDF_PASSWORD="12345"
```

Substitua `12345` pelos 5 primeiros dígitos do seu CPF (somente números).

## Conversão

Com o venv ativo e `BB_PDF_PASSWORD` definida (necessária para PDFs do BB):

```bash
python convert.py
```

O script percorre todos os PDFs em `faturas-pdf/`, gera um CSV correspondente em `faturas-csv/` com a mesma hierarquia de pastas e ordena as transações por data (da mais antiga para a mais recente).

Para converter um arquivo específico:

```bash
python convert.py --pdf faturas-pdf/inter/2026/06/fatura-inter-2026-06.pdf
```

## Formato do CSV

Cada arquivo gerado contém as colunas:

| Coluna     | Descrição                                      |
|------------|------------------------------------------------|
| `data`     | Data da transação (`AAAA/MM/DD`)               |
| `descricao`| Estabelecimento ou lançamento                  |
| `valor`    | Valor em reais, sempre positivo (ex.: `101,77`) |

## Estrutura esperada

```
faturas-pdf/
  bb/2026/06/OUROCARD FACIL VISA.pdf
  inter/2026/06/fatura-inter-2026-06.pdf

faturas-csv/          # gerado pelo script
  bb/2026/06/OUROCARD FACIL VISA.csv
  inter/2026/06/fatura-inter-2026-06.csv
```

## Bancos suportados

- `inter/` — Banco Inter
- `bb/` — Banco do Brasil (Ourocard)
