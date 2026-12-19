# Tarefas do projeto

## Correção do CI

| ID | Tarefa | Estado | Executor | Evidência / aceite |
| --- | --- | --- | --- | --- |
| CI-014 | Corrigir ambiente Python, executar testes e bloquear regressões de lint | Validada localmente; CI remoto após push | DevSquad | Ubuntu 24.04, Python 3.11–3.13, actions v7; [política e baseline](.github/lint/README.md); publicação autorizada na main |

## Interpretação e indicativo local de desempenho

| ID | Tarefa | Estado | Executor | Evidência / aceite |
| --- | --- | --- | --- | --- |
| COMP-PO-01 | Especificar guia e indicativo por objetivo | Concluída | DevSquad PO | [US-COMP-001](docs/historias/US-COMP-001-interpretar-comparacao.md), [US-COMP-002](docs/historias/US-COMP-002-indicativo-desempenho.md) |
| COMP-ARQ-02 | Definir algoritmo, contrato e integração | Concluída | DevSquad Architect | [SDD-013](docs/changes/013-guia-indicativo-desempenho.md) |
| COMP-DEV-03 | Implementar cálculo, UI e guia no README | Concluída | DevSquad Backend + Frontend + Lead | [Guia](README.md#como-interpretar-a-comparação), cálculo local e UI; QA e review aprovados |
| COMP-QA-04 | Validar histórias e regressões | APROVADO | DevSquad QA | [142 testes e nove verificações em Chromium](docs/qa/013-guia-indicativo.md) |
| COMP-REV-05 | Revisar entrega após QA | APROVADO | DevSquad Reviewer | [Revisão independente sem bloqueadores](docs/reviews/013-guia-indicativo.md) |

## Capturas da tela inicial

| ID | Tarefa | Estado | Executor | Evidência / aceite |
| --- | --- | --- | --- | --- |
| DOC-012 | Capturar tela inicial nos temas claro e escuro e documentar modelos opcionais para começar | Concluída; revisão documental aprovada | DevSquad Frontend | [README](README.md#tela-inicial), duas capturas sintéticas e comandos de download com fontes oficiais; nenhum modelo baixado ou benchmark executado |

Este arquivo registra a demanda de análise opcional por IA e seus próximos passos. O [backlog existente](docs/backlog.md) preserva as demandas anteriores; nenhuma foi apagada ou reclassificada nesta investigação.

| ID | Tarefa | Estado | Executor | Evidência / aceite |
| --- | --- | --- | --- | --- |
| IA-INV-01 | Investigar arquitetura, critérios, UX, três provedores, privacidade, custos e limites | Concluída documentalmente; integrações não homologadas | DevSquad Lead, Architect e PO | [Investigação](docs/investigacao-analise-ia.md), fontes oficiais e [ADR proposta](docs/adr/007-analise-ia-opcional-byok.md) |
| IA-SPEC-02 | Formalizar SDD/BDD, limiar de evidência, equilíbrio e contrato OpenAPI | Pendente | DevSquad PO + Architect | Payload mínimo, respostas/erros, consentimento, concorrência e fingerprint definidos; nenhuma divergência com implementação anunciada |
| IA-BE-03 | Implementar projeção, validação, endpoint e adaptadores OpenRouter/OpenAI/Anthropic | Pendente | DevSquad Backend | Chave efêmera, destinos fixos, timeout, schema, sem retries pagos ou exposição em estado/log/export |
| IA-FE-04 | Implementar painel opcional, chave mascarada, prévia e relatório associado à comparação | Pendente | DevSquad Frontend | Sem chamada automática; eventos/revisões existentes reutilizados; teclado/temas/foco; resposta antiga nunca atribuída a novo snapshot |
| IA-DOC-05 | Atualizar privacidade, segurança, README, arquitetura e rastreabilidade | Pendente | DevSquad Lead + DevSecOps | Exceção cloud opt-in explícita, retenção/custo sem promessas indevidas, baseline local preservada |
| IA-QA-06 | Executar testes sintéticos, suíte existente, navegador e cenários de privacidade/concorrência | Pendente | DevSquad QA | Matriz da investigação atendida; veredito funcional APROVADO/REPROVADO com evidências |
| IA-LIVE-07 | Validar um modelo por provedor com chamada autenticada autorizada | Pendente; requer autorização de envio/custo e chave por canal seguro | DevSquad QA | Acesso/modelo/usage/schema/erros reais registrados sem segredo; não equivale a homologação Windows/Docker |
| IA-REV-08 | Revisar implementação, privacidade e aderência ao contrato após QA | Pendente | DevSquad Reviewer | Revisão independente aprovada; nenhum gate presumido pela pesquisa documental |

## Consulta de benchmarks de GPU

| ID | Tarefa | Estado | Executor | Evidência / aceite |
| --- | --- | --- | --- | --- |
| GPU-PESQ-01 | Salvar pesquisa paralela de bases GPU × tokens/s | Concluída documentalmente | DevSquad | [Pesquisa e fontes](docs/pesquisa-gpu-tokens.md); sem importação ou benchmark próprio |
| GPU-PO-02 | Escrever história para consulta de GPUs por link externo | Especificada; implementação pendente | DevSquad PO | [US-GPU-001](docs/historias/US-GPU-001-consultar-benchmarks.md); critérios BDD, sem preço ou fonte de alimentação |
| GPU-FE-03 | Incluir link para LocalScore no painel de ambiente | Pendente | DevSquad Frontend | Link acessível, explícito, sem envio de dados e independente de IA/benchmark |
| GPU-QA-04 | Validar critérios da história do link | Pendente | DevSquad QA | Teclado, destino, nova aba, GPU desconhecida e preservação do benchmark |

## Decisões propostas — análise por IA

- Três provedores no escopo; análise de métricas apenas e uma comparação terminal por solicitação.
- Chave por uso; sem custódia, cache ou armazenamento. Relatório somente na memória da aba no MVP.
- Aliases locais para candidatos; sem prompt, respostas, erros brutos ou identificadores de máquina no payload cloud.
- Sem vencedor quando a evidência não sustenta comparação; nenhuma afirmação de qualidade geral do modelo.
- Context7 indisponível nesta sessão; documentação oficial consultada como fallback. Revalidar APIs e condições de conta antes da implementação.

## Fora desta entrega de investigação

Nenhum código funcional, dependência, modelo, serviço, CI, commit ou publicação foi alterado. A investigação não autoriza chamadas pagas nem declara QA/Review de feature implementada.
