# SDD-013 — Guia de leitura e indicativo local de desempenho

Data: 15/12/2026. Estado: implementada; [QA](../qa/013-guia-indicativo.md) e [review](../reviews/013-guia-indicativo.md) aprovados.

Histórias: [US-COMP-001](../historias/US-COMP-001-interpretar-comparacao.md) e [US-COMP-002](../historias/US-COMP-002-indicativo-desempenho.md).

## Decisão técnica

Uma função pura `performance_indication(state)` em `backend/metrics.py` calcula os dois objetivos a partir das linhas da comparação. `BenchmarkManager.snapshot()` e `load_history()` acrescentam o resultado derivado na chave `performance_indication`, depois de copiar o estado e fora do lock. Não salvar essa chave em `manager.state` ou no envelope histórico. O JSON exportado do snapshot inclui o campo; CSV e schema persistido permanecem iguais. Históricos restaurados recebem novo cálculo, nunca recomendação obsoleta persistida.

Reutilizar `statistics.median` e os campos existentes; não alterar `summarize()` nem métricas medidas. A nova função precisa filtrar números estritamente porque `summarize()` não expõe amostra válida por métrica. Nenhuma dependência, endpoint ou chamada externa nova.

## Contrato aditivo do snapshot

`performance_indication` é objeto com duas chaves obrigatórias: `tokens_per_s` e `first_text_s`. Cada uma contém:

| Campo | Tipo e significado |
| --- | --- |
| `status` | `recommended`, `tie` ou `insufficient_data` |
| `reason` | `null` no sucesso/empate; caso contrário um código descrito abaixo |
| `winners` | Lista de nomes de modelos; vazia quando insuficiente |
| `candidates` | Lista na ordem dos modelos selecionados, cada item com `model` (string), `median` (número finito ou null), `valid_repetitions` (inteiro >= 0) |

Não incluir texto livre do modelo ou nova nota numérica. A chave do objetivo já define unidade e direção: `tokens_per_s` maximiza tokens/s; `first_text_s` minimiza segundos. O frontend mapeia códigos para mensagens em português. Acrescentar schemas e campo ao contrato `docs/openapi.yaml`, inclusive estado retornado por carga de histórico e export JSON quando compartilhar schema.

## Algoritmo e precedência

1. `status` running/cancelling: ambos insuficientes, motivo `active`, sem candidatos/vencedores. Idle ou ausência de configuração: `no_comparison`.
2. Estado terminal diferente de completed: `unsuccessful`; não escolher sobreviventes de falhas/cancelamentos.
3. Validar configuração: lista de strings não vazias e distintas, inteiro de repetições válido (não bool), linhas em lista. Menos de dois candidatos distintos: `too_few_models`. Configuração malformada: `inconsistent_runs`.
4. A coleção de pares `(model, run)` deve corresponder exatamente ao produto modelos selecionados × runs 1..repetitions, sem duplicados, modelo estranho, run bool/fracionário/fora da faixa, linha não objeto ou estado diferente de completed. Caso contrário `inconsistent_runs`. Nunca excluir silenciosamente uma linha ou candidato.
5. Para cada objetivo e candidato, reunir somente runs > 1 e números int/float não booleanos, finitos, com velocidade > 0 ou latência >= 0. Calcular mediana sem arredondamento e `valid_repetitions`; sem números, mediana null. Não confundir ausência de métrica com ausência de execução.
6. Se qualquer candidato tiver menos de duas repetições válidas naquele objetivo: `insufficient_data`, motivo `too_few_samples`, sem vencedores; manter candidatos/medianas/contagens para explicar a insuficiência. O outro objetivo pode continuar elegível.
7. Caso contrário selecionar maior/menor mediana. Um vencedor: `recommended`; mais de um com mediana exatamente igual ao melhor valor: `tie`. Preservar ordem de seleção nos vencedores. Não arredondar antes da igualdade e não usar tolerância ou confiança estatística.

Quando a insuficiência for global (passos 1–4), `candidates` fica vazio para ambos os objetivos. A função não altera seu argumento. Números medianos devem ser finitos; tratar resultado não finito como indisponível, sem serializar NaN/Infinity.

Mensagens de UI: `active` = aguarde encerrar; `no_comparison` = execute ou abra uma comparação; `unsuccessful` = refaça sem falhas/cancelamentos; `too_few_models` = selecione ao menos dois modelos; `inconsistent_runs` = comparação incompleta/inconsistente, execute novamente; `too_few_samples` = use ao menos três execuções por modelo e obtenha duas repetições válidas para cada candidato.

## Interface

Na área Resultados, um `<details>` de consulta opcional “Melhor desempenho neste teste”, fechado inicialmente. Um seletor nativo com label “Objetivo” oferece “Gerar tokens mais rápido” (default) e “Começar a responder mais rápido”. O seletor só altera apresentação local, nunca parâmetros do benchmark.

Resultado textual apresenta destaque/empate ou “Dados insuficientes” e motivo. Apresentar candidatos com mediana, unidade e contagem válida por objetivo. Usar `textContent` e elementos existentes; nomes não são HTML. Mostrar aviso permanente “Desempenho neste teste; não avalia a qualidade das respostas.” e regra das duas repetições/empate exato sem garantia estatística. Valores visuais arredondados nunca decidem vencedores; quando distinção for menor que a precisão exibida, informar essa limitação ou apresentar precisão suficiente.

Renderizar a indicação em toda atualização de estado, antes do retorno antecipado por assinatura das linhas/resumo. Guardar apenas o último objeto derivado no frontend para mudar objetivo; sobrescrevê-lo ao trocar comparação, inclusive estado ativo ou insuficiente. Falta do campo em fixture/servidor antigo deve limpar qualquer destaque anterior e exibir indisponibilidade, sem quebrar a tela. Não adicionar campo ao formulário de geração.

## README e documentação

Seção “Como interpretar a comparação” com unidades, direção desejável, primeira chamada separada, mediana de repetições e exemplo sintético 20/30/100 = 30 tokens/s. Explicar tempos, entrada/saída/cache, desconhecidos, falhas e os dois objetivos. Não criar ranking universal, preço, orientação de fonte de alimentação ou avaliação de qualidade. Atualizar rastreabilidade/índice e tarefas quando entregues.

## Validação exigida

- Função pura: vencedores distintos por objetivo, empates exatos, diferenças pequenas, latência zero, velocidade zero inválida, bool/NaN/infinito/negativos/ausentes, mediana e exclusão run 1.
- Elegibilidade: estado ativo/idle/falha/cancelado, um candidato, amostra insuficiente por objetivo, execução faltante/duplicada/estranha, nenhum vencedor reaproveitado.
- Manager: snapshot e load_history devolvem campo consistente; estado/histórico não persistem resultado derivado. Export JSON aceita schema aditivo.
- UI: controle nomeado, foco visível, atualização de objetivo/comparação, fallback sem campo, nomes renderizados como texto; sem chamadas externas.
- Suíte existente e `git diff --check`; QA seguido de review independente. Nenhum modelo precisa ser baixado ou executado.
