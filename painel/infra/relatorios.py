import csv
import io
import json
from abc import ABC, abstractmethod


class GeradorRelatorio(ABC):
    @abstractmethod
    def render(self, resultado) -> str: ...


class RelatorioTexto(GeradorRelatorio):
    def render(self, resultado) -> str:
        linhas = [
            "PAINEL DE NOTAS — RESUMO",
            f"Alunos processados: {len(resultado.alunos)}",
            f"Registros de nota válidos: {len(resultado.notas)} | inválidos: {len(resultado.notas_invalidas)}",
            "",
            "Situação dos alunos",
        ]

        for item in resultado.situacoes:
            linhas.append(
                f"  {item['nome']:<22} {item['turma']}  média {item['media']:.2f}  {item['situacao']}"
            )

        linhas.append("")
        linhas.append("Média por disciplina")
        for disciplina, media in resultado.medias_por_disciplina.items():
            linhas.append(f"  {disciplina:<12} {media:.2f}")

        linhas.append("")
        linhas.append(f"Erros encontrados ({len(resultado.erros)})")
        for erro in resultado.erros:
            linhas.append(f"  {erro.arquivo}:{erro.linha}  {erro.mensagem}")

        return "\n".join(linhas) + "\n"


class RelatorioJson(GeradorRelatorio):
    def render(self, resultado) -> str:
        return json.dumps(resultado.to_dict(), ensure_ascii=False, indent=2) + "\n"


class RelatorioCsv(GeradorRelatorio):
    def render(self, resultado) -> str:
        arquivo = io.StringIO()
        escritor = csv.writer(arquivo, lineterminator="\n")
        escritor.writerow(("matricula", "nome", "turma", "media", "situacao"))
        for item in resultado.situacoes:
            escritor.writerow(
                (
                    item["matricula"],
                    item["nome"],
                    item["turma"],
                    f"{item['media']:.2f}",
                    item["situacao"],
                )
            )
        return arquivo.getvalue()


def criar_gerador(formato: str):
    geradores = {
        "texto": RelatorioTexto,
        "json": RelatorioJson,
        "csv": RelatorioCsv,
    }
    return geradores[formato]()
