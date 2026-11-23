import json
import tempfile
import unittest
from pathlib import Path

from painel.core.entidades import Aluno, Nota
from painel.core.metricas import (
    media_por_disciplina,
    situacao_alunos,
    vincular_notas_aos_alunos,
)
from painel.core.validador import separar_registros, validar_aluno, validar_nota
from painel.infra.relatorios import (
    GeradorRelatorio,
    RelatorioCsv,
    RelatorioJson,
    RelatorioTexto,
    criar_gerador,
)
from painel.services.processamento import executar_processamento


class TestPainel(unittest.TestCase):
    def setUp(self):
        self.config = {
            "media_aprovacao": 6.0,
            "media_recuperacao": 4.0,
            "nota_maxima": 10.0,
        }

    def test_media_e_situacao_aluno(self):
        aluno1 = Aluno(
            1001,
            "Ana",
            "3A",
            [Nota(1001, "Matemática", "P1", 8.0), Nota(1001, "Matemática", "P2", 6.0)],
        )
        self.assertEqual(aluno1.media(), 7.0)
        self.assertEqual(aluno1.situacao(6.0, 4.0), "aprovado")

        aluno2 = Aluno(1002, "Bruno", "3B", [Nota(1002, "Matemática", "P1", 5.996)])
        self.assertEqual(aluno2.situacao(6.0, 4.0), "recuperação")

        aluno3 = Aluno(1003, "Carla", "3C", [Nota(1003, "Física", "P1", 3.5)])
        self.assertEqual(aluno3.situacao(6.0, 4.0), "reprovado")

    def test_aluno_sem_notas(self):
        aluno = Aluno(1004, "Daniel", "3A")
        self.assertEqual(aluno.media(), 0.0)
        self.assertEqual(aluno.situacao(6.0, 4.0), "reprovado")

    def test_validacao_alunos(self):
        registros = [
            {"linha": 2, "matricula": "1001", "nome": "  Ana Souza ", "turma": "3A"},
            {"linha": 3, "matricula": "1001", "nome": "Duplicado", "turma": "3B"},
            {"linha": 4, "matricula": "10x7", "nome": "Bianca", "turma": "3C"},
            {"linha": 5, "matricula": "1050", "nome": "", "turma": "3A"},
        ]

        validos, invalidos = separar_registros(registros, validar_aluno, self.config)

        self.assertEqual(len(validos), 1)
        self.assertEqual(validos[0].nome, "Ana Souza")
        self.assertEqual(len(invalidos), 3)
        self.assertEqual(invalidos[0].tipo, "matricula_duplicada")
        self.assertEqual(invalidos[1].tipo, "matricula_invalida")
        self.assertEqual(invalidos[2].tipo, "campo_vazio")

    def test_validacao_notas(self):
        alunos = [Aluno(1001, "Ana", "3A")]
        registros = [
            {"linha": 2, "matricula": "1001", "disciplina": "Física", "avaliacao": "P1", "nota": "0.0"},
            {"linha": 3, "matricula": "1001", "disciplina": "Física", "avaliacao": "P1", "nota": "8.0"},
            {"linha": 4, "matricula": "9999", "disciplina": "Física", "avaliacao": "P1", "nota": "7.5"},
            {"linha": 5, "matricula": "1001", "disciplina": "Física", "avaliacao": "P2", "nota": "12.0"},
            {"linha": 6, "matricula": "1001", "disciplina": "Física", "avaliacao": "T1", "nota": "-1.0"},
            {"linha": 7, "matricula": "1001", "disciplina": "História", "avaliacao": "P1", "nota": "oito"},
            {"linha": 8, "matricula": "9999", "disciplina": "", "avaliacao": "P1", "nota": "abc"},
        ]

        validas, invalidas = separar_registros(
            registros, validar_nota, self.config, alunos=alunos
        )

        self.assertEqual(len(validas), 1)
        self.assertEqual(len(invalidas), 6)
        self.assertEqual(invalidas[0].tipo, "avaliacao_duplicada")
        self.assertEqual(invalidas[1].tipo, "matricula_inexistente")
        self.assertEqual(invalidas[2].tipo, "nota_fora_do_intervalo")
        self.assertEqual(invalidas[3].tipo, "nota_fora_do_intervalo")
        self.assertEqual(invalidas[4].tipo, "nota_invalida")
        self.assertEqual(invalidas[5].tipo, "campo_vazio")

    def test_metricas_e_geradores_relatorio(self):
        alunos = [Aluno(1001, "Ana", "3A"), Aluno(1002, "Bruno", "3B")]
        notas = [
            Nota(1001, "Matemática", "P1", 8.0),
            Nota(1001, "Física", "P1", 6.0),
            Nota(1002, "Matemática", "P1", 4.0),
        ]

        alunos = vincular_notas_aos_alunos(alunos, notas)
        situacoes = situacao_alunos(alunos, self.config)
        medias = media_por_disciplina(notas)

        self.assertEqual(situacoes[0]["situacao"], "aprovado")
        self.assertEqual(situacoes[1]["situacao"], "recuperação")
        self.assertEqual(medias["Matemática"], 6.0)
        self.assertEqual(medias["Física"], 6.0)

        self.assertIsInstance(criar_gerador("texto"), GeradorRelatorio)
        self.assertIsInstance(criar_gerador("texto"), RelatorioTexto)
        self.assertIsInstance(criar_gerador("json"), RelatorioJson)
        self.assertIsInstance(criar_gerador("csv"), RelatorioCsv)

    def test_processamento_com_arquivos_temporarios(self):
        with tempfile.TemporaryDirectory() as pasta:
            base = Path(pasta)
            alunos_csv = base / "alunos.csv"
            notas_csv = base / "notas.csv"
            config_json = base / "config.json"

            alunos_csv.write_text(
                "matricula,nome,turma\n"
                "1001,Ana Souza,3A\n"
                "1001,Duplicado,3B\n",
                encoding="utf-8",
            )
            notas_csv.write_text(
                "matricula,disciplina,avaliacao,nota\n"
                "1001,Matemática,P1,8.0\n"
                "9999,Matemática,P1,5.0\n",
                encoding="utf-8",
            )
            config_json.write_text(json.dumps(self.config), encoding="utf-8")

            resultado = executar_processamento(
                {"alunos": alunos_csv, "notas": notas_csv, "config": config_json}
            )

            self.assertEqual(len(resultado.alunos), 1)
            self.assertEqual(len(resultado.notas), 1)
            self.assertEqual(len(resultado.erros), 2)

            texto = criar_gerador("texto").render(resultado)
            dados_json = json.loads(criar_gerador("json").render(resultado))
            self.assertIn("Ana Souza", texto)
            self.assertEqual(dados_json["resumo"]["total_erros"], 2)


if __name__ == "__main__":
    unittest.main()
