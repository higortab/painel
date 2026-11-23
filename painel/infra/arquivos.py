import csv
import json
from pathlib import Path


def _limpar(valor):
    if valor is None:
        return ""
    return valor.strip()


def carregar_notas(caminho):
    registros = []
    with Path(caminho).open(encoding="utf-8", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        numero_linha = 2
        for linha in leitor:
            registros.append(
                {
                    "linha": numero_linha,
                    "matricula": _limpar(linha.get("matricula")),
                    "disciplina": _limpar(linha.get("disciplina")),
                    "avaliacao": _limpar(linha.get("avaliacao")),
                    "nota": _limpar(linha.get("nota")),
                }
            )
            numero_linha += 1
    return registros


def carregar_alunos(caminho):
    registros = []
    with Path(caminho).open(encoding="utf-8", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        numero_linha = 2
        for linha in leitor:
            registros.append(
                {
                    "linha": numero_linha,
                    "matricula": _limpar(linha.get("matricula")),
                    "nome": _limpar(linha.get("nome")),
                    "turma": _limpar(linha.get("turma")),
                }
            )
            numero_linha += 1
    return registros


def carregar_config(caminho):
    with Path(caminho).open(encoding="utf-8") as arquivo:
        return json.load(arquivo)
