from dataclasses import asdict, dataclass, field


@dataclass
class Nota:
    matricula: int
    disciplina: str
    avaliacao: str
    nota: float


@dataclass
class Aluno:
    matricula: int
    nome: str
    turma: str
    notas: list = field(default_factory=list)

    def media(self):
        if len(self.notas) == 0:
            return 0.0

        soma = 0.0
        for item in self.notas:
            soma += item.nota
        return soma / len(self.notas)

    def situacao(self, media_aprovacao, media_recuperacao):
        media_atual = self.media()
        if media_atual >= media_aprovacao:
            return "aprovado"
        elif media_atual >= media_recuperacao:
            return "recuperação"
        else:
            return "reprovado"


@dataclass
class ErroValidacao:
    arquivo: str
    linha: int
    tipo: str
    mensagem: str


@dataclass
class ResultadoProcessamento:
    alunos: list
    notas: list
    alunos_invalidos: list
    notas_invalidas: list
    situacoes: list
    medias_por_disciplina: dict

    @property
    def erros(self):
        return self.alunos_invalidos + self.notas_invalidas

    def to_dict(self):
        situacoes_json = []
        for item in self.situacoes:
            situacoes_json.append(
                {
                    "matricula": item["matricula"],
                    "nome": item["nome"],
                    "turma": item["turma"],
                    "media": round(item["media"], 2),
                    "situacao": item["situacao"],
                }
            )

        medias_json = {}
        for disciplina, media in self.medias_por_disciplina.items():
            medias_json[disciplina] = round(media, 2)

        erros_json = []
        for erro in self.erros:
            erros_json.append(asdict(erro))

        return {
            "resumo": {
                "alunos_processados": len(self.alunos),
                "notas_validas": len(self.notas),
                "notas_invalidas": len(self.notas_invalidas),
                "total_erros": len(self.erros),
            },
            "situacao_alunos": situacoes_json,
            "media_por_disciplina": medias_json,
            "erros": erros_json,
        }
