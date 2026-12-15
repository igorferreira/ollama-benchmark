# US-COMP-001 — Entender os números da comparação

Data: 15/12/2026. Responsável: DevSquad PO. Prioridade: P1.
Estado: **implementada; QA e review aprovados**. Evidências: [QA](../qa/013-guia-indicativo.md) e [review](../reviews/013-guia-indicativo.md).

## PRD resumido e história

**Como** pessoa que compara modelos locais, **quero** encontrar no README uma explicação prática dos números apresentados, **para** interpretar velocidade e espera sem confundir desempenho com qualidade da resposta.

Valor: reduzir a interpretação manual equivocada. Aceite verificável: seção encontrável, conceitos corretos e exemplo sintético reproduzível por leitura, sem novas métricas de uso ou telemetria.

## Escopo do MVP

Uma seção “Como interpretar a comparação” no README, com orientação de leitura, unidades e exemplo explicitamente fictício. Explicar tokens/s, primeiro texto, primeiro conteúdo, total medido versus total Ollama, carga, processamento do prompt, geração e tokens de entrada/saída/cache.

Explicar que a primeira chamada fica separada e não comprova cache frio. O resumo usa mediana das repetições concluídas; valores ausentes não viram zero e o número válido pode variar por métrica. Explicar falhas, cancelamentos e o indicativo local da US-COMP-002.

## Critérios de aceite

1. **Dado** um leitor do README, **quando** procurar como interpretar os resultados, **então** encontrará a seção com o significado das métricas, unidades e direção desejável: maior tokens/s, menor latência.
2. **Dadas** repetições sintéticas de 20, 30 e 100 tokens/s, **quando** o exemplo explicar o resumo, **então** mostrará mediana 30 tokens/s e deixará a primeira chamada fora desse cálculo.
3. **Dada** uma métrica ausente ou tentativa falha/cancelada, **quando** o guia explicar a tabela, **então** esclarecerá que ausência não significa zero e que consumo dessas tentativas pode ser desconhecido.
4. **Dado** o total de tokens, **quando** o guia explicar cache, **então** esclarecerá que cache integra a entrada e não deve ser somado novamente.
5. **Dados** dois modelos com vantagens diferentes, **quando** o guia explicar a escolha, **então** distinguirá começar a responder rápido de gerar tokens rapidamente e não declarará qualidade sem avaliar respostas.
6. **Dado** o indicativo local, **quando** o guia explicá-lo, **então** documentará os objetivos, elegibilidade, empate exato nas medianas e abstenção da US-COMP-002, sem prometer confiança estatística.

## Fora do escopo

Download ou execução de modelos, IA externa, avaliação semântica, preço, fonte de alimentação, compra de hardware e alteração das métricas já medidas.

Implementação do indicativo: [US-COMP-002](US-COMP-002-indicativo-desempenho.md).
