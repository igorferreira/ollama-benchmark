# US-COMP-002 — Identificar destaque de desempenho por objetivo

Data: 15/12/2026. Responsável: DevSquad PO. Prioridade: P1.
Estado: **implementada; QA e review aprovados**. Evidências: [QA](../qa/013-guia-indicativo.md) e [review](../reviews/013-guia-indicativo.md).

## PRD resumido e história

**Como** pessoa que compara modelos locais, **quero** consultar um indicativo calculado de desempenho por objetivo, **para** identificar o destaque daquele teste sem interpretar manualmente todas as linhas.

Valor: decisão explicável com os dados já medidos. O recurso local não exige IA, chave, internet ou nova geração. Não identifica o modelo mais inteligente nem recomenda compra.

## Escopo e regras do MVP

- Exibir, na área de resultados da comparação selecionada, uma consulta opcional com dois objetivos: **Começar a responder mais rápido** e **Gerar tokens mais rápido**. Escolha inicial: gerar tokens mais rápido.
- Considerar somente os modelos selecionados da mesma comparação; nunca misturar datas ou históricos distintos. A consulta não altera os resultados nem inicia testes.
- Elegibilidade conservadora: comparação concluída sem falhas/cancelamentos, ao menos dois modelos distintos e todas as execuções planejadas presentes e concluídas. Linhas duplicadas ou inconsistentes impedem indicação.
- Para o objetivo escolhido, cada modelo deve ter ao menos duas repetições válidas após a primeira chamada. Valores válidos devem ser números finitos; latência aceita zero, velocidade exige valor maior que zero. Métricas ausentes/inválidas não entram na mediana. Informar a quantidade válida por candidato e objetivo; se algum candidato ficar abaixo de duas, não emitir indicação naquele objetivo.
- Calcular a mediana das repetições: vence a menor mediana de primeiro texto ou a maior mediana de tokens/s, conforme objetivo. Primeira chamada não participa.
- Medianas exatamente iguais no melhor valor recebem “Empate”, sem vencedor único. Não arredondar valores antes de decidir; se valores diferentes parecerem iguais na apresentação, mostrar precisão suficiente ou explicar a diferença inferior à precisão exibida.
- O limiar de duas repetições é uma regra de produto, não teste de significância nem garantia estatística. Pequenas diferenças observadas não comprovam superioridade estável. Não combinar métricas em nota ou pesos ocultos.
- Exibir objetivo, modelo(s), medianas, unidade e número de repetições válidas. Mostrar aviso de escopo: “Desempenho neste teste; não avalia a qualidade das respostas.”
- Quando faltar elegibilidade, exibir “Dados insuficientes” com motivo acionável. Comparação ativa deve informar que é preciso aguardar seu término; jamais reutilizar um vencedor antigo.

## Critérios de aceite em BDD

1. **Dados** dois modelos elegíveis, **quando** o usuário consultar primeiro texto, **então** o menor valor mediano será destacado; ao escolher geração, o maior tokens/s será destacado. Vencedores podem ser diferentes.
2. **Dadas** medianas de geração de 100 e 100 tokens/s, **quando** consultar geração, **então** haverá empate; com 100 e 99, haverá destaque único, sem alegação de significância estatística.
3. **Dadas** medianas de primeiro texto de 1,00 e 1,00 s, **quando** consultar latência, **então** haverá empate; com 1,00 e 1,01 s, haverá destaque único. Com zero e valor positivo, apenas zero será o destaque.
4. **Dada** comparação ativa, cancelada, falha, incompleta, com um modelo ou menos de duas repetições válidas por candidato, **quando** consultar o indicativo, **então** não haverá vencedor e será mostrado o motivo.
5. **Dada** métrica ausente, não finita, negativa, booleana ou velocidade zero, **quando** calcular o objetivo correspondente, **então** o valor não será convertido em zero e não entrará na mediana; a contagem válida será reduzida. Com menos de duas medições válidas em algum candidato, a indicação ficará indisponível.
6. **Dada** primeira chamada muito lenta ou rápida, **quando** calcular, **então** ela não mudará o destaque baseado nas repetições.
7. **Dado** que o usuário troca a comparação exibida, **quando** consultar o indicativo, **então** verá apenas os candidatos e evidências da nova comparação, sem resultado antigo.
8. **Dado** uso por teclado ou leitor de tela, **quando** mudar o objetivo, **então** o controle terá nome acessível, foco visível e resultado textual; cor não será o único sinal.
9. **Dada** qualquer consulta, **quando** o resultado aparecer, **então** não ocorrerá chamada externa, download ou nova inferência, nem alteração dos valores originais.

## Fora do escopo

IA externa e histórias BYOK, qualidade semântica, ranking universal, comparação entre históricos, preço, fonte de alimentação, recomendação de hardware, downloads, mudança do benchmark ou confiança percentual.

O arquiteto define o encaixe mínimo no código e contrato. QA valida regras com dados sintéticos, incluindo limites de empate e troca de comparação. Guia de leitura: [US-COMP-001](US-COMP-001-interpretar-comparacao.md).
