# ADR-007 — Análise opcional por IA com chave por solicitação

Estado: **proposta**, não implementada. Data: 09/12/2026.

## Contexto

O usuário solicita reduzir a interpretação manual dos benchmarks com uma análise opcional por OpenRouter, OpenAI ou Anthropic/Claude usando sua própria chave. A baseline trabalha localmente, salva comparações e compartilha estado entre abas. Enviar o snapshot integral exporia prompt, resposta e outros dados desnecessários.

## Decisão proposta

Adicionar ação explícita de análise de uma comparação terminal, com backend local intermediando uma chamada HTTPS a destino fixo. Preservar Python stdlib, CSP de mesma origem e cliente Ollama local separado. Produzir projeção mínima com aliases de modelos, parâmetros e evidências calculadas; não enviar prompt, respostas ou inventário.

A chave pertence exclusivamente à solicitação e nunca ao estado global, histórico, exportação, logs ou armazenamento do navegador. A análise fica na memória da aba e vinculada a fingerprint local do snapshot; não modifica o benchmark nem seu schema persistido.

A aplicação calcula e valida as evidências; a IA recomenda entre candidatos elegíveis, explica trade-offs ou declara insuficiência. A saída tem schema e referências verificáveis, mas texto livre não recebe garantia de correção. A conclusão limita-se a desempenho observado, sem avaliar qualidade semântica.

Usar adaptadores pequenos para os contratos documentados dos três provedores, sem SDK ou framework. Não permitir URLs arbitrárias, ferramentas do modelo, retries pagos automáticos, fallback silencioso de modelo ou persistência de credencial. Falha externa mantém o benchmark utilizável.

## Alternativas e consequências

- Ranking apenas determinístico é suficiente para ordenar uma métrica e serve de base local. A IA acrescenta interpretação multivariada e explicação; não substitui cálculo ou validação.
- Chamada direta do browser exporia credencial a mais superfícies e exigiria mudanças de CSP; rejeitada para o MVP.
- Persistência de chave ou cofre de credenciais adicionaria responsabilidade sem solicitação; fora do MVP.
- Enviar respostas para avaliar qualidade amplia escopo, custo e privacidade; requer demanda e critérios próprios.
- Catálogo dinâmico, múltiplos juízes, análise entre históricos e persistência de relatórios ficam fora do MVP.
- A capacidade cloud muda a promessa local-only: PRIVACY, SECURITY, SDD, OpenAPI e README precisam atualização junto da implementação.
- A conta do provedor define acesso, preço e retenção; controles locais não garantem zero cobrança ou zero retenção remota.

## Condições para implementação

Formalizar BDD, projeção, elegibilidade e contrato; revalidar documentação/modelos e autenticação; executar QA sintético, navegador e revisão independente. Smoke autenticado depende de credencial segura e autorização de custo/envio. Esta ADR não registra aprovação ou homologação desses passos.

Detalhes, evidências e fontes: [investigação](../investigacao-analise-ia.md). Execução: [TASKS.md](../../TASKS.md).
