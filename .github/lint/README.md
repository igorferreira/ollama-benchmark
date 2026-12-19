# Pylint incremental

O CI executa todos os checks do Pylint, com Python 3.12 e dependências fixadas em
`requirements.txt`. O baseline registra os 609 diagnósticos presentes no commit
`6f8c68f`, antes da correção do CI. Nenhuma categoria foi desabilitada.

`scripts/check_pylint.py` bloqueia diagnósticos novos e aumentos de ocorrências por
arquivo, símbolo, objeto e mensagem. Remoções e mudanças de número de linha passam.
Para duplicações, compara os módulos envolvidos e o tamanho dos blocos, pois o
Pylint pode alternar o trecho exibido entre os arquivos de origem.
Falhas fatais, erros de uso e saída inválida da ferramenta bloqueiam o CI.
O baseline não é regenerado automaticamente. Ao corrigir dívida antiga, remova as
entradas correspondentes; não adicione novas entradas para fazer um check passar.

Os quatro diagnósticos de categoria error existentes foram inspecionados: importação
de `msvcrt` dentro do ramo exclusivo de Windows; dois acessos a `best` protegidos
por `best is None` em `HistoryRepository._scan`; um retorno de `_cgroup_memory`
indexado em teste com fixture válida. São limitações da análise estática naquele
ambiente. Os demais diagnósticos continuam como dívida de estilo e manutenção.

O gate incremental substitui o workflow antigo que falhava antes de executar o
Pylint; não significa que a dívida existente foi corrigida. A suíte de testes passa
a ser obrigatória em Python 3.11, 3.12 e 3.13, sem Ollama ou download de modelos.

Reprodução local, usando Python 3.12 em um ambiente virtual:

```sh
python -m pip install -r .github/lint/requirements.txt
python scripts/check_pylint.py
python -m unittest discover -s tests -v
```

O lint cobre arquivos Python rastreados pelo Git. Adicione arquivos novos ao índice
antes da validação local. A matriz é uma amostra das versões suportadas, não uma
certificação de todas as versões futuras, Windows ou Docker.
