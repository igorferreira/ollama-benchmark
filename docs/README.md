# Documentação do Ollama Benchmark Local

Pacote SDD da baseline de **28/10/2026**, escrito a partir do código já implementado. É uma especificação retrospectiva verificável; o fluxo spec-first para mudanças futuras é definido explicitamente. A extensão de tema claro/escuro integra esta rodada de documentação e manutenção.

## Ordem de leitura

| Documento | Finalidade |
| --- | --- |
| [Guia visual da interface](../README.md#conheça-a-interface) | Captura geral e imagens explicadas de cada área, com dados demonstrativos |
| [SDD: produto, requisitos e BDD](sdd.md) | Visão, escopo, atores, requisitos funcionais/não funcionais, regras, histórias e estados |
| [Arquitetura](arquitetura.md) | C4, componentes, threads, confiança, dados, sequências e deploy |
| [Especificação técnica](especificacao-tecnica.md) | Endpoints, schemas, unidades, erros, limites, concorrência, CLI/env e exportações |
| [OpenAPI 3.1](openapi.yaml) | Contrato legível por ferramentas, com sintaxe JSON válida como YAML |
| [Rastreabilidade e validação](rastreabilidade.md) | Requisito → código → testes nomeados → evidência e lacunas |
| [Operação](operacao.md) | Início, Docker, tema, exportação, diagnóstico e privacidade |
| [Backlog](backlog.md) | Tarefas planejadas, incluindo validação Docker Desktop/Windows |
| [Desenvolvimento spec-first](desenvolvimento.md) | Processo de mudança, estratégia de testes, checks e gates |
| [Camadas e revisão SOLID](revisao-solid.md) | Avaliação por princípio com símbolos concretos e melhorias somente propostas |
| [Segurança e privacidade](../SECURITY.md) | Limites de uso local, tratamento de dados e relato responsável |
| [Dados e critérios técnicos de privacidade/LGPD](../PRIVACY.md) | Fluxos, retenção, exportação, minimização e limites da avaliação técnica |

## Mudanças orientadas por especificação

- [SDD-001 — Separação de responsabilidades](changes/001-separacao-responsabilidades.md): registro prospectivo escrito antes da refatoração, com mapeamento e critérios verificáveis.

- [SDD-002 — Ícone e PWA](changes/002-pwa-icone.md): instalação, manifesto, ícones e limites de cache local.
- [SDD-003 — Acompanhamento ao vivo e FAQ](changes/003-tokens-tempo-real-faq.md): progresso sem estimativa falsa de tokens, acumulado, ajuda e privacidade.
- [SDD-004 — Resumo dinâmico do ambiente](changes/004-resumo-ambiente-dinamico.md): inventário mínimo volátil, origem, snapshots e visual acessível.

- [SDD-005 — Biblioteca local de pedidos](changes/005-biblioteca-pedidos.md): exemplos, filtros, prévia e aplicação explícita sem iniciar teste.
- [SDD-006 — Nome local e cabeçalho](changes/006-hostname-e-cabecalho.md): hostname volátil e acesso destacado ao guia.

- [SDD-007 — Histórico local](changes/007-historico-local.md): JSON terminal no perfil, recuperação e carga protegida.
- [SDD-008 — Refinamento visual](changes/008-refinamento-visual-impeccable.md): resultados, configuração, ajuda, polling e legendas.

## Decisões arquiteturais

- [ADR-001 — Python stdlib e interface web local](adr/001-python-stdlib-web-local.md).
- [ADR-002 — Execução sequencial e estado transitório](adr/002-execucao-sequencial-estado-transitorio.md).
- [ADR-003 — Fronteira local e proteções HTTP](adr/003-fronteira-local-e-protecao-http.md).
- [ADR-004 — Docker opcional e redes distintas](adr/004-docker-opcional-redes.md).
- [ADR-005 — Separação de responsabilidades no backend](adr/005-separacao-responsabilidades-backend.md).

- [ADR-006 — Histórico JSON terminal no perfil](adr/006-historico-json-terminal-perfil.md).

ADRs 001–004 registram retrospectivamente decisões presentes na implementação inicial; não inventam aprovação formal anterior ao desenvolvimento. ADR-005 e SDD-001 acompanham a demanda explícita de refatoração desta rodada.

## O que este pacote afirma

Código nativo e Docker Linux, suíte Python e fluxo de navegador foram executados na entrega descrita pela matriz. Windows e Docker Desktop têm instruções, mas não foram executados. Cache frio, isolamento do Ollama, utilização GPU e garantia de performance não são recursos oferecidos.

Publicar o código no GitHub não significa disponibilizar um servidor web público. A aplicação continua destinada a uso pessoal local. Auditoria e publicação do repositório são gates próprios da entrega; esta documentação não substitui aprovação de segurança.

As evidências `test-results/`, `TEST_RESULTS.md` e relatórios de auditoria são arquivos locais ignorados, não distribuídos no repositório público. A matriz contém um resumo honesto e os comandos de reprodução; não depende de links para arquivos ausentes num clone público.

## Manter consistente

Altere primeiro os requisitos/BDD e contratos afetados, implemente, valide e atualize a matriz. Se houver divergência, identifique-a como desvio e corrija documento ou código segundo a intenção autorizada; não declare como implementado algo que só aparece no plano. Referências cruzadas e limites concretos devem ser conferidos contra os símbolos atuais, não contra memória de conversas.

A [SDD-009 — scripts de início/parada](changes/009-scripts-start-stop.md) descreve os quatro wrappers da raiz, identidade do processo e limites de plataforma.

- [SDD-010 — Falhas de geração e tokens](changes/010-falhas-de-geracao-e-contagem.md): estado global correto, motivo visível e interpretação segura de históricos anteriores.

- [DOC-011 — Guia visual no README](changes/011-guia-visual-readme.md): capturas da interface real com dados sintéticos e explicação de cada área.

## Pesquisa e história — consulta de GPUs

- [Pesquisa de bases GPU × tokens/s](pesquisa-gpu-tokens.md): fontes, limites e decisão de usar link, sem preço ou fonte de alimentação.
- [US-GPU-001 — Consultar benchmarks públicos](historias/US-GPU-001-consultar-benchmarks.md): história do PO e critérios de aceite; implementação pendente.

## Investigação de evolução — análise por IA

- [Investigação de análise opcional por IA](investigacao-analise-ia.md): proposta, evidências, provedores, riscos e critérios de aceite; sem implementação.
- [ADR-007 proposta](adr/007-analise-ia-opcional-byok.md): chave por solicitação e projeção mínima de métricas.
- [Tarefas da demanda](../TASKS.md): investigação concluída documentalmente; implementação e homologação pendentes.

## Guia e indicativo local de desempenho

- [Como interpretar a comparação](../README.md#como-interpretar-a-comparação): leitura prática dos números e exemplo sintético.
- [US-COMP-001](historias/US-COMP-001-interpretar-comparacao.md) e [US-COMP-002](historias/US-COMP-002-indicativo-desempenho.md): histórias e critérios de aceite.
- [SDD-013](changes/013-guia-indicativo-desempenho.md): contrato do algoritmo determinístico e da interface, independente da proposta de IA externa.
