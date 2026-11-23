from .entidades import Aluno, ErroValidacao, Nota


def campo_vazio(registro, campos):
    vazios = []
    for campo in campos:
        valor = registro.get(campo)
        if valor is None or str(valor).strip() == "":
            vazios.append(campo)
    return vazios


def nota_invalida(valor_nota):
    try:
        float(valor_nota)
        return False
    except (TypeError, ValueError):
        return True


def nota_fora_do_intervalo(valor_nota, nota_maxima):
    if valor_nota < 0 or valor_nota > nota_maxima:
        return True
    else:
        return False


def matricula_inexistente(matricula, alunos):
    for aluno in alunos:
        if aluno.matricula == matricula:
            return False
    return True


def avaliacao_duplicada(matricula, disciplina, avaliacao, notas_validas):
    for existente in notas_validas:
        if (
            existente.matricula == matricula
            and existente.disciplina == disciplina
            and existente.avaliacao == avaliacao
        ):
            return True
    return False


def validar_nota(registro, notas_validas, config, alunos=None, arquivo="notas.csv"):
    linha = registro.get("linha", 0)
    if arquivo == "":
        arquivo = "notas.csv"
    if alunos is None:
        alunos = []

    vazios = campo_vazio(registro, ["matricula", "disciplina", "avaliacao", "nota"])
    if len(vazios) > 0:
        campos = ", ".join(vazios)
        erro = ErroValidacao(arquivo, linha, "campo_vazio", f"campo obrigatório vazio ({campos})")
        return None, erro

    nota_texto = str(registro["nota"]).strip()
    if nota_invalida(nota_texto):
        erro = ErroValidacao(arquivo, linha, "nota_invalida", f"nota inválida ('{nota_texto}')")
        return None, erro

    nota_numero = float(nota_texto)
    if nota_fora_do_intervalo(nota_numero, config["nota_maxima"]):
        erro = ErroValidacao(
            arquivo,
            linha,
            "nota_fora_do_intervalo",
            f"nota fora do intervalo ({nota_numero})",
        )
        return None, erro

    matricula_texto = str(registro["matricula"]).strip()
    try:
        matricula_numero = int(matricula_texto)
    except ValueError:
        matricula_numero = None

    if matricula_numero is None or matricula_inexistente(matricula_numero, alunos):
        erro = ErroValidacao(
            arquivo,
            linha,
            "matricula_inexistente",
            f"matrícula inexistente ({matricula_texto})",
        )
        return None, erro

    disciplina = str(registro["disciplina"]).strip()
    avaliacao = str(registro["avaliacao"]).strip()

    if avaliacao_duplicada(matricula_numero, disciplina, avaliacao, notas_validas):
        erro = ErroValidacao(
            arquivo,
            linha,
            "avaliacao_duplicada",
            f"avaliação duplicada ({matricula_numero}, {disciplina}, {avaliacao})",
        )
        return None, erro

    nota_valida = Nota(
        matricula=matricula_numero,
        disciplina=disciplina,
        avaliacao=avaliacao,
        nota=nota_numero,
    )
    return nota_valida, None


def matricula_invalida(valor_matricula):
    try:
        int(valor_matricula)
        return False
    except (TypeError, ValueError):
        return True


def matricula_duplicada(matricula, alunos_validos):
    for existente in alunos_validos:
        if existente.matricula == matricula:
            return True
    return False


def validar_aluno(registro, alunos_validos, config, alunos=None, arquivo="alunos.csv"):
    linha = registro.get("linha", 0)
    if arquivo == "":
        arquivo = "alunos.csv"

    vazios = campo_vazio(registro, ["matricula", "nome", "turma"])
    if len(vazios) > 0:
        campos = ", ".join(vazios)
        erro = ErroValidacao(arquivo, linha, "campo_vazio", f"campo obrigatório vazio ({campos})")
        return None, erro

    matricula_texto = str(registro["matricula"]).strip()
    if matricula_invalida(matricula_texto):
        erro = ErroValidacao(
            arquivo,
            linha,
            "matricula_invalida",
            f"matrícula inválida ('{matricula_texto}')",
        )
        return None, erro

    matricula_numero = int(matricula_texto)
    if matricula_duplicada(matricula_numero, alunos_validos):
        erro = ErroValidacao(
            arquivo,
            linha,
            "matricula_duplicada",
            f"matrícula {matricula_numero} já cadastrada",
        )
        return None, erro

    aluno_valido = Aluno(
        matricula=matricula_numero,
        nome=str(registro["nome"]).strip(),
        turma=str(registro["turma"]).strip(),
    )
    return aluno_valido, None


def separar_registros(registros, funcao_validar, config, alunos=None, arquivo=""):
    validos = []
    invalidos = []

    for registro in registros:
        entidade, erro = funcao_validar(registro, validos, config, alunos, arquivo)
        if erro is not None:
            invalidos.append(erro)
        else:
            validos.append(entidade)

    return validos, invalidos
