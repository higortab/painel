# Painel de Notas da Turma

Aplicação em Python organizada em camadas (`core/`, `infra/` e `services/`) para ler arquivos CSV de alunos e notas, validar registros sem interromper o processamento, calcular médias e situação de cada aluno e gerar relatórios via linha de comando.

## Estrutura do projeto

```text
painel/
    painel/
        __main__.py
        main.py
        core/
            entidades.py
            metricas.py
            validador.py
        infra/
            arquivos.py
            relatorios.py
        services/
            processamento.py
    data/
    tests/
    README.md
```

## Execução

A partir da raiz do projeto (`painel/`):

```bash
python -m painel \
  --alunos data/alunos.csv \
  --notas data/notas.csv \
  --config data/config.json \
  --formato texto \
  --output output/
```

Formatos suportados em `--formato`: `texto` (padrão), `json` e `csv`.

Exemplo em JSON:

```bash
python -m painel \
  --alunos data/alunos.csv \
  --notas data/notas.csv \
  --config data/config.json \
  --formato json \
  --output output/
```

Os arquivos gerados (`relatorio.txt`, `relatorio.json` ou `relatorio.csv`, além de `painel.log`) são salvos na pasta informada em `--output` (criada automaticamente caso não exista).

## Testes

Para executar a suíte de testes unitários:

```bash
python -m unittest discover -s tests
```
