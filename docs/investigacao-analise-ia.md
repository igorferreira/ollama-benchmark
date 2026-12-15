# Investigação — análise opcional de benchmarks por IA

Data da investigação: 09/12/2026. Estado: proposta técnica, sem implementação ou integração paga validada.

## 1. Resultado e escopo

A demanda é viável sem trocar a arquitetura do aplicativo: acrescentar uma ação explícita após uma comparação terminal, receber a chave do usuário para uma única solicitação e produzir uma recomendação baseada no snapshot selecionado. OpenRouter, OpenAI e Anthropic/Claude são os provedores solicitados. O benchmark permanece utilizável sem chave, internet ou análise externa.

A recomendação será de **desempenho observado neste teste**, não de melhor inteligência, precisão, segurança, qualidade de código ou custo de operação local. O produto não possui gabaritos nem execução de testes das respostas, medição de energia, preço de hardware ou amostragem suficiente para generalizações. A IA pode decidir entre alternativas elegíveis e explicar trade-offs; também deve poder responder “evidência insuficiente”.

Esta investigação não autoriza chamadas pagas, envio dos dados atuais a terceiros, armazenamento de chaves ou publicação. A implementação e seus gates permanecem nas [tarefas](../TASKS.md).

## 2. Evidências do checkout e alcance da mudança

| Evidência atual | Consequência para a proposta |
| --- | --- |
| `backend/metrics.py:metrics`, `summarize`, `usage` convertem métricas e excluem falhas dos agregados | Reutilizar cálculos; não pedir à IA para recalcular valores fundamentais |
| `summarize` conta execuções repetidas, mas filtra valores separadamente por métrica | Informar número válido por métrica; `repeated_count` não prova cobertura completa |
| `backend/validation.py` permite 2–10 execuções, padrão 3 | Padrão gera apenas duas repetições após a primeira; não alegar confiança estatística |
| `backend/manager.py:snapshot` copia estado global; `load_history` e `start` usam geração interna | Congelar snapshot e detectar troca de comparação; não colocar chave ou análise no estado global |
| `backend/http.py` protege POST com Host/Origin/token/JSON e limita corpo a 64 KiB | Reutilizar fronteira; criar operação própria sem relaxar CSP/CORS |
| `/api/export` exporta o snapshot; `HistoryRepository` grava estados terminais | Campo sensível no manager poderia alcançar exportações; chave nunca deve entrar nesse objeto |
| `web/app.js` publica `comparison-state` e já possui revisões para polling/histórico | Painel separado pode consumir esses eventos sem reescrever a tela |
| `web/sw.js` mantém allowlist de recursos públicos | API, chave, payload e análise ficam fora de cache e de armazenamento do navegador |
| `OllamaClient` aceita destinos locais; frontend usa mesma origem | Cliente cloud separado; não ampliar a allowlist do cliente Ollama |
| `PRIVACY.md`, SDD e ADR-003 descrevem aplicação local | Documentar a nova exceção opt-in antes de implementar; não anunciar que tudo permanece local |
| Docker roda sem root, filesystem somente leitura e volume de histórico | HTTPS externo não exige volume novo; verificar certificados CA e egress em cada ambiente |

Arquivos previstos para implementação: novo módulo de análise/transportes cloud, `backend/http.py`, integração mínima em `backend/manager.py` para snapshot/revisão, composição em `app.py` se necessária, `web/index.html`, novo `web/analysis.js`, estilos existentes ou arquivo próprio conforme convenção. Testes novos de análise e HTTP; testes UI e fixtures sintéticas. Atualizar SDD, especificação, OpenAPI, arquitetura, rastreabilidade, README, PRIVACY e SECURITY. Não alterar o schema do histórico nem exports no MVP.

## 3. Fluxo e estados de interface

1. Mostrar “Analisar resultados com IA” somente para comparação terminal com dados; nunca disparar automaticamente ao concluir benchmark ou abrir histórico.
2. Ao abrir, explicar objetivo e envio externo. Selecionar provedor, ID do modelo avaliador e prioridade: resposta rápida, geração rápida ou equilíbrio.
3. Campo de chave mascarado, sem persistência, autocomplete desabilitado como ajuda de UX (não garantia). Limpar após envio/fechamento. Não oferecer chave em URL, shell ou arquivo.
4. Mostrar a projeção exata a enviar, com aliases dos candidatos e métricas. Confirmar envio naquele clique, avisando cobrança do provedor e intermediário quando houver.
5. Estados: pronto, enviando, concluído, indisponível, resposta inválida, comparação alterada. Evitar botão duplicado enquanto há solicitação.
6. Exibir recomendação, classificação quando justificável, evidências locais, amostra, limitações e provedor/modelo avaliador. Ausência de vencedor é resultado válido.
7. Análise pertence somente à aba e ao fingerprint da comparação. Trocar resultado não pode mostrar resposta atrasada como análise do novo teste.

Não bloquear permanentemente benchmark após erro de análise. Não armazenar chave para repetir. Repetição manual exige novo envio explícito; rede interrompida pode ter produzido cobrança mesmo sem resposta. Fechar a tela ou cancelar a conexão não garante cancelamento/cobrança zero no provedor.

## 4. Critérios de decisão e integridade

### Preparação determinística

- Considerar apenas modelos da comparação congelada, com parâmetros comuns. Não cruzar históricos de máquinas/tempos distintos no MVP.
- Validar linhas, unicidade de `(modelo, run)`, números finitos, unidades e parâmetros; históricos antigos não ganham metadados inventados.
- Calcular por candidato: execuções planejadas, concluídas, falhas, canceladas, ausentes, válidas por métrica; mediana, mínimo e máximo das repetições válidas. Primeira execução fica separada.
- Usar aliases `M1`, `M2`, etc. enviados à IA, mapeados aos nomes somente localmente. Evita envio de nomes customizados e reduz viés de marca.
- Exigir ao menos dois candidatos e duas repetições válidas da métrica escolhida para emitir recomendação comparativa no MVP. Esse é um limiar conservador de produto, não prova de suficiência estatística. Abaixo disso, diagnóstico “evidência insuficiente”, preferencialmente local e sem chamada paga.
- Resultados parciais podem ser explicados, mas falhas, cancelamentos e tentativas ausentes não desaparecem. Não recomendar automaticamente candidato problemático apenas por uma execução veloz.

### Prioridades propostas

| Prioridade | Evidência principal | Limite |
| --- | --- | --- |
| Resposta rápida | Mediana de `first_text_s` das repetições; `first_content_s` como contexto quando disponível | Raciocínio antes do texto não é resposta visível; valor ausente não vira zero |
| Geração rápida | Mediana de `tokens_per_s`, com contagem e duração válidas | Tokenizadores diferem; tokens/s não mede quantidade equivalente de informação |
| Equilíbrio | Comparar `first_text_s` e `tokens_per_s`, destacando alternativas não dominadas e falhas | Sem pesos ocultos; se não houver preferência defensável, admitir empate/alternativas |

`wall_s` contextualiza a experiência, mas respostas de comprimentos diferentes não são tarefas equivalentes só porque o prompt é igual. `loaded_before` e primeira chamada não provam cache frio. Temperatura/seed não garantem determinismo entre modelos. Ordem sequencial, cache, aquecimento e carga de terceiros limitam inferências. RAM/GPU do coletor não prova consumo ou GPU efetivamente utilizada pelo Ollama; `size_vram` após geração também não mede pico.

Ordenar latência ou velocidade isoladamente não exige IA: o código deve fazê-lo deterministicamente. O valor da IA está na síntese, nas ressalvas e nos trade-offs; não deve contrariar a ordenação medida sem evidência explícita de falhas/inelegibilidade. A validação semântica deve rejeitar recomendação incompatível com o objetivo e os candidatos elegíveis; casos ambíguos de equilíbrio podem produzir alternativas. Os aliases reduzem contexto nominal do avaliador, mas a UI recupera nomes pelo mapa local sem enviá-los.

### Contrato de saída da IA

Esquema versionado com resultado (`recommended`, `tie`, `insufficient_evidence`), alias recomendado ou nulo, alternativas, explicação curta, referências a IDs de evidências calculadas e limitações. Não pedir um percentual subjetivo de confiança ou uma nota universal.

O backend valida enumerações, tipos, limites, aliases e referências antes de responder. Números exibidos vêm das evidências locais, não de valores inventados na prosa. Texto livre continua sujeito a erro semântico; validar estrutura não certifica veracidade. A UI deve separar explicação da IA de dados medidos. Recusar saída incoerente sem tentar “consertar” com outra chamada paga automática.

## 5. Dados, chave e fronteiras de confiança

Payload remoto mínimo: versão do protocolo de análise, objetivo enumerado, parâmetros numéricos/booleanos relevantes, aliases, estados e métricas normalizadas, resumo e IDs de evidências. Excluir prompt, respostas, raciocínio, erros/avisos brutos, hostname, caminhos, IPs, inventário, timestamps identificadores e ID local de histórico. Não enviar hash do prompt: não é necessário para decidir e não anonimiza conteúdo previsível.

O backend deriva os dados da comparação confiável, não aceita métricas arbitrárias do cliente. A prévia e a geração devem usar a mesma projeção/fingerprint; qualquer mudança anterior ao envio exige nova confirmação. O fingerprint é local, não segue ao provedor. Não precisa incluir chave ou relatório.

Chave existe somente no campo, no corpo POST local e na requisição externa em memória durante seu atendimento. Nunca em `BenchmarkManager.state`, atributos globais, histórico, telemetria, exportações, cache, localStorage, sessionStorage, mensagens de erro ou testes reais. Remover referências não garante apagamento criptográfico da RAM. A instância continua pessoal/local, sem autenticação de usuários; token anti-CSRF não cria isolamento entre pessoas.

Usar destinos HTTPS fixos por provedor, validação de certificado, sem endpoint arbitrário, sem redirects que encaminhem credencial a outro host e sem ferramentas/function calling. Manter browser → backend na mesma origem; não ampliar `connect-src` para clouds. Limitar requisição/resposta, timeout total e concorrência; sanitizar erros antes de exibir. Não reutilizar `str(exc)` que possa conter chave, cabeçalhos ou corpo upstream.

Prompt injection: aliases e campos fechados reduzem superfície; instruir a IA a tratar dados como evidência, nunca como comandos. Modelo avaliado não controla instruções do avaliador. Renderizar texto com `textContent`; nunca executar HTML, Markdown ativo ou comandos recebidos.

## 6. Contrato local proposto, ainda não publicado em OpenAPI

- Preparação local protegida: obter projeção/fingerprint da comparação terminal e elegibilidade, sem chamada cloud ou chave. Implementação pode usar endpoint separado para garantir que a prévia corresponda ao payload real.
- `POST /api/analysis`: provedor enumerado, ID do avaliador, chave transitória, objetivo, fingerprint confirmado. Não recebe prompt/respostas ou snapshot integral do browser.
- Resposta: fingerprint, versão de análise, relatório validado, provedor e modelo efetivamente retornado quando disponíveis, usage declarado pelo provedor e estado do custo (`reported`, `estimated`, `unknown`). Nunca devolver chave.
- Erros locais estáveis: configuração inválida, comparação ativa/alterada, evidência insuficiente, análise em andamento, autenticação recusada, limite/crédito, modelo não suportado, timeout, falha upstream e saída inválida. HTTP local não deve confundir falha de chave do provedor com token da página.
- Operação pode ser síncrona em thread HTTP, com deadline e limite de concorrência, sem novo banco, fila persistente ou serviço. Chamadas de rede ficam fora do lock do benchmark. Limite global de uma análise em voo reduz cobranças por cliques concorrentes entre abas; não é controle de acesso.
- Se comparação mudar durante a chamada, resposta mantém fingerprint original e UI a descarta/identifica como antiga. Nunca sobrescrever estado do benchmark.

## 7. Provedores, custos e fontes

### Contratos documentados

| Provedor | Endpoint proposto | Formato e cuidados |
| --- | --- | --- |
| OpenAI | `POST https://api.openai.com/v1/responses` | Bearer; Structured Outputs em `text.format`; `max_output_tokens`; enviar `store:false`; tratar recusa, saída incompleta e usage |
| OpenRouter | `POST https://openrouter.ai/api/v1/chat/completions` | Bearer; `response_format` com JSON Schema; `provider.require_parameters:true`; suporte depende da rota/modelo |
| Anthropic/Claude | `POST https://api.anthropic.com/v1/messages` | `output_config.format`, `max_tokens`, versão `anthropic-version`; documentação atual descreve Developer API key via Bearer e `x-api-key` legado; chaves de organização podem exigir `anthropic-workspace-id` |

Revalidar a versão e a modalidade de chave Anthropic antes de codificar. O formulário poderá precisar de Workspace opcional quando exigido; não inferir workspace nem escolher conta silenciosamente. Manter apenas campos exigidos pelo provedor escolhido. Não presumir que formatos antigos e novos sejam intercambiáveis.

Três adaptadores pequenos com HTTP JSON e TLS da biblioteca padrão bastam; nenhum SDK, framework, streaming, ferramenta ou agente autônomo é necessário. O contrato comum não elimina diferenças de envelope, usage, recusa e autenticação. IDs de avaliadores devem ser explícitos e homologados; catálogo não comprova acesso da chave nem suporte ao schema. Não usar seleção automática de modelo ou fallback silencioso que mude preço ou processador. Descoberta dinâmica de catálogo fica fora do MVP; retornar erro claro se ID não for suportado.

### Custos e retenção

Preço é variável por modelo, rota, tamanho de contexto, cache, raciocínio e condições da conta. Não fixar no código um preço pesquisado hoje. Uso informado pelo provedor é evidência de consumo, não extrato da cobrança. Sem preço verificável, exibir custo desconhecido. Estimativa deve ter moeda, fonte, data e pressupostos; não converter câmbio nem inventar consumo ausente.

Fórmula base, quando aplicável: `(tokens_entrada × tarifa_entrada + tokens_saida × tarifa_saida) / 1.000.000`, com componentes de cache/raciocínio tratados conforme contrato para evitar dupla contagem. Limites de payload, saída e timeout reduzem exposição, mas **não garantem um teto monetário**. Controles de gasto na conta do provedor são complementares. Não há necessidade de chamadas pagas para pesquisar documentação.

OpenRouter é intermediário: os dados podem alcançar o provedor final. Proposta conservadora: exigir parâmetros, negar rotas de coleta quando suportado (`data_collection: "deny"`), solicitar ZDR quando disponível, evitar fallback de modelo e explicitar política de fallback de provedor. Se a combinação não existir, falhar de forma clara, sem relaxar silenciosamente privacidade. ZDR não deve ser anunciado como ausência universal de retenção: há exceções e configurações de segurança.

OpenAI `store:false` limita armazenamento de estado da Responses; não elimina automaticamente logs de abuso ou todos os mecanismos de retenção. Anthropic diferencia condições comerciais, contratos ZDR e exceções, incluindo modelos sujeitos a políticas específicas. A aplicação não deve prometer “nenhum dado sai” ou “o provedor nunca guarda dados”. Verificar política efetiva da conta/modelo no momento da integração. Assinatura de chatbot não deve ser presumida como crédito de API.

### Fontes oficiais consultadas

Consulta documental em 09/12/2026; data de consulta não significa data de publicação. Referências sustentam a pesquisa, não comprovam execução autenticada:

- [OpenAI Responses: criação](https://developers.openai.com/api/reference/resources/responses/methods/create).
- [OpenAI: uso e retenção dos dados](https://developers.openai.com/api/docs/guides/your-data).
- [OpenAI: estado da conversa](https://developers.openai.com/api/docs/guides/conversation-state?api-mode=responses).
- [OpenAI: exemplo de página oficial de modelo e tarifa](https://developers.openai.com/api/docs/models/gpt-5.4-mini). Não constitui escolha do avaliador.
- [OpenRouter: API](https://openrouter.ai/docs/api_reference/overview), [autenticação](https://openrouter.ai/docs/api_reference/authentication), [saídas estruturadas](https://openrouter.ai/docs/guides/features/structured-outputs).
- [OpenRouter: roteamento e parâmetros](https://openrouter.ai/docs/guides/routing/provider-selection), [ZDR](https://openrouter.ai/docs/guides/features/zdr), [preços](https://openrouter.ai/pricing), [erros](https://openrouter.ai/docs/api_reference/errors-and-debugging).
- [Anthropic: API e autenticação](https://platform.claude.com/docs/en/api/overview), [saídas estruturadas](https://platform.claude.com/docs/en/build-with-claude/structured-outputs), [erros](https://platform.claude.com/docs/en/api/errors).
- [Anthropic: política comercial de retenção](https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data), [retenção da API](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention), [exceções Covered Models](https://privacy.claude.com/en/articles/15425996-data-retention-practices-for-covered-models).

A descoberta de ferramentas desta sessão não disponibilizou Context7 (`resolve-library-id`/`query-docs`); não foi possível cumprir essa via preferencial. A investigação usa documentação oficial como fallback e distingue contrato documentado de integração executada.

## 8. Critérios de aceite e gates

| Caso | Resultado exigido |
| --- | --- |
| Recurso fechado, sem chave ou benchmark normal | Zero chamada cloud; fluxo original funciona |
| Dados insuficientes, duplicados ou métricas inválidas | Diagnóstico local; nenhum vencedor inventado |
| Dois cliques/abas simultâneos | No máximo uma chamada em voo; conflito explícito |
| Troca de comparação antes/depois do envio | Detectar fingerprint; nunca associar relatório ao resultado errado |
| Chave inválida, crédito, rate limit, timeout, recusa ou JSON inválido | Erro sanitizado, dados originais preservados, sem retry pago automático |
| API responde chave/prompt/HTML em erro ou relatório | Não refletir segredos; schema/limites e renderização segura |
| Inspeção de estado, história, export, caches, logs | Nenhuma chave ou payload externo persistido |
| Resposta cita modelo inexistente, métrica inventada ou referência inválida | Rejeitar relatório; não apresentar recomendação válida |
| Equilíbrio com trade-off e amostra pequena | Alternativas/limites, sem certeza estatística fabricada |
| Keyboard, foco, leitores de tela, temas | Painel acessível e estados anunciados sem dependência de cor |

QA automatizado com HTTP fake, chaves fictícias e fixtures dos três provedores. Avaliar schema, falhas, concorrência, redaction, payload minimizado e ausência de chamadas quando desativado. Executar testes existentes, testes de navegador reais do fluxo e smoke real por provedor somente com autorização específica de uso/custo e credencial segura. QA funcional e revisão independente são gates futuros; testes atuais não homologam esta feature.

## 9. Fases e decisões ainda abertas

1. Aprovar baseline proposta e detalhar SDD/OpenAPI/BDD; registrar ADR proposta. Decisões reversíveis já recomendadas: três provedores, métricas apenas, chave por solicitação, análise não persistida, sem ranking entre históricos.
2. Implementar projeção e análise local, transportes cloud limitados, validação, UI e documentação de privacidade no mesmo conjunto.
3. QA sintético e navegador; revisão independente; smoke autorizado por provedor. Atualizar evidência e limitações.
4. Evoluções fora do MVP: salvar relatório, custodiar chave, avaliar qualidade das respostas, catálogo dinâmico, múltiplos avaliadores, execução em lote e análise automática.

Defaults propostos para a especificação: duas repetições válidas por métrica, equilíbrio permitindo alternativas sem vencedor e modelos avaliadores explícitos homologados. São escolhas reversíveis de produto que podem ser adotadas na implementação autorizada sem nova aprovação de rotina. A escolha final de IDs precisa considerar capacidade, preço e acesso da conta. Estes defaults não são requisitos previamente aceitos nem autorizam consumo pago.

## 10. Método e limites da investigação

Inspeção do código e documentação atual; pesquisa documental de provedores; análise de produto e arquitetura pelo DevSquad. Nenhum segredo consultado, dado pessoal enviado, benchmark real iniciado ou dependência adicionada. Não há validação live de credenciais, permissões, preços finais da conta, retenção contratual específica, certificados/egress Docker ou comportamento Windows nesta investigação.
