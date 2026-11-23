from pathlib import Path

from ..core.entidades import ResultadoProcessamento
from ..core.metricas import (
    media_por_disciplina,
    situacao_alunos,
    vincular_notas_aos_alunos,
)
from ..core.validador import separar_registros, validar_aluno, validar_nota
from ..infra.arquivos import carregar_alunos, carregar_config, carregar_notas


def executar_processamento(caminhos):
    caminho_alunos = Path(caminhos["alunos"])
    caminho_notas = Path(caminhos["notas"])
    caminho_config = Path(caminhos["config"])

    alunos_raw = carregar_alunos(caminho_alunos)
    notas_raw = carregar_notas(caminho_notas)
    config = carregar_config(caminho_config)

    alunos_validos, alunos_invalidos = separar_registros(
        alunos_raw, validar_aluno, config, arquivo=caminho_alunos.name
    )

    notas_validas, notas_invalidas = separar_registros(
        notas_raw, validar_nota, config, alunos=alunos_validos, arquivo=caminho_notas.name
    )

    alunos_validos = vincular_notas_aos_alunos(alunos_validos, notas_validas)
    situacoes = situacao_alunos(alunos_validos, config)
    medias_disciplinas = media_por_disciplina(notas_validas)

    return ResultadoProcessamento(
        alunos=alunos_validos,
        notas=notas_validas,
        alunos_invalidos=alunos_invalidos,
        notas_invalidas=notas_invalidas,
        situacoes=situacoes,
        medias_por_disciplina=medias_disciplinas,
    )
