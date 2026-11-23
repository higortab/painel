def vincular_notas_aos_alunos(alunos, notas):
    for aluno in alunos:
        aluno.notas = []
        for nota in notas:
            if nota.matricula == aluno.matricula:
                aluno.notas.append(nota)
    return alunos


def media_por_disciplina(ocorrencias_validas):
    total_disciplinas = {}
    for ocorrencia in ocorrencias_validas:
        if ocorrencia.disciplina in total_disciplinas:
            total_disciplinas[ocorrencia.disciplina]["total"] += ocorrencia.nota
            total_disciplinas[ocorrencia.disciplina]["qtd"] += 1
        else:
            total_disciplinas[ocorrencia.disciplina] = {
                "total": ocorrencia.nota,
                "qtd": 1,
            }

    medias_disciplinas = {}
    for disciplina in sorted(total_disciplinas):
        valores = total_disciplinas[disciplina]
        medias_disciplinas[disciplina] = valores["total"] / valores["qtd"]

    return medias_disciplinas


def situacao_alunos(alunos_validos, config):
    media_aprovacao = config["media_aprovacao"]
    media_recuperacao = config["media_recuperacao"]

    resultado = []
    for aluno in alunos_validos:
        resultado.append(
            {
                "matricula": aluno.matricula,
                "nome": aluno.nome,
                "turma": aluno.turma,
                "media": aluno.media(),
                "situacao": aluno.situacao(media_aprovacao, media_recuperacao),
            }
        )
    return resultado
