# SDD-010 — Falhas de geração e disponibilidade dos tokens

Registro prospectivo criado antes da correção. O QA confirmou que erros por execução eram preservados, mas o conjunto recebia completed ao terminar o loop, mesmo quando todas as tentativas falhavam. Isso escondia o motivo em detalhes recolhidos e parecia uma falha de captura de tokens.

## Contrato

Uma comparação com qualquer execução failed termina como failed, preservando as linhas concluídas e suas métricas. Cancelamento continua prioritário. Completed significa que o conjunto terminou sem falhas de execução. Não há novo enum, retry automático nem alteração silenciosa de think/logprobs.

O resumo de falhas informa quantidade, primeira causa e orientação quando a mensagem do Ollama indica falta de suporte a raciocínio ou logprobs. Geração rejeitada não produz tokens finais; não inventar contagem zero ou estimativa. Metadados instrumentados indisponíveis são distintos de falha: geração válida continua completed e mantém a contagem final autoritativa.

Na leitura de históricos antigos, completed acompanhado de linhas failed passa a ser apresentado como failed, com motivo. Os arquivos originais permanecem inalterados. A regra vale para restauração, listagem e exportação do estado carregado.

## Interface e aceite

- Falha e causa visíveis junto aos resultados, independentemente do estado dos painéis de detalhes ou da consulta de modelos.
- Acesso explícito às mensagens de todas as execuções.
- Opção de raciocínio descrita como solicitação que exige suporte do modelo.
- Regressões sintéticas: todas falham; sucesso/falha misturados; contador final ausente; histórico legado normalizado sem reescrita; observação opcional ausente com tokens finais válidos.
- Testes reais usam pedido sintético separado, sem substituir a comparação do usuário ou modificar suas opções.

Fontes primárias consultadas via Context7: [controles de raciocínio](https://github.com/ollama/ollama/blob/main/docs/capabilities/thinking.mdx) e [métricas do protocolo](https://github.com/ollama/ollama/blob/main/api/types.go). Compatibilidade depende do modelo e da versão do Ollama.

## Resultado

QA independente **APROVADO**. A suíte passou 124/124 testes em 25,616 s com ResourceWarning como erro; as cinco regressões reforçadas passaram em 0,004 s. Sintaxe JavaScript e git diff --check passaram.

A investigação confirmou rejeição HTTP 400 por solicitação de raciocínio a um modelo sem suporte. As duas tentativas falharam antes de gerar tokens. Duas chamadas reais separadas, com pedido sintético e raciocínio desligado, retornaram oito tokens finais e oito observados cada, com conferência matched. As opções da comparação original foram preservadas.

Após reinício pelos scripts nativos, o app restaurou a comparação antiga como failed e apresentou a causa. Os cinco arquivos JSON locais mantiveram hashes idênticos. O alerta permaneceu após atualizar modelos; o botão abriu os erros e moveu o foco. Em 375 e 1440 px, nos temas claro e escuro, o alerta e a orientação ficaram visíveis sem overflow horizontal.

Evidências privadas e ignoradas: test-results/qa-missing-tokens.local.md, tokens-real-qa.local.json, tokens-runtime-fix.local.json e tokens-ui-fix.local.json. Nenhum pedido ou resposta do usuário foi incluído na documentação pública.

Limites: testes reais cobrem o modelo e as opções exercitados, sem garantir compatibilidade universal. Windows real, leitor de tela e interação por toque físico não foram homologados nesta correção. Sem commit ou push nesta solicitação.
