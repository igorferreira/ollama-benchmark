# QA — Guia e indicativo de desempenho

Data: 15/12/2026. Responsável: DevSquad QA.

**Veredito: APROVADO.** Todos os critérios das histórias US-COMP-001 e US-COMP-002 foram verificados. Sem bloqueio encontrado.

## Escopo e critérios

| História / critérios | Evidência | Resultado |
| --- | --- | --- |
| US-COMP-001, 1–2 | Revisão do README: seção encontrável, métricas, unidades, direção e exemplo fictício 20/30/100 com mediana 30, primeira chamada separada. | Passou |
| US-COMP-001, 3–4 | README distingue desconhecido de zero, consumo de falhas/cancelamentos e cache como parte da entrada. | Passou |
| US-COMP-001, 5–6 | README distingue objetivos e qualidade; documenta elegibilidade, empate exato, abstenção e ausência de garantia estatística. | Passou |
| US-COMP-002, 1–3 | Testes da função pura: objetivos com vencedores diferentes, empate exato, diferença pequena sem arredondamento e latência zero. Verificação adicional de latência 1/1 e 1/1,01. | Passou |
| US-COMP-002, 4–6 | Testes cobrem comparação ativa/falha/cancelada, modelo único, linhas ausentes/duplicadas/inválidas, amostra insuficiente, métricas nulas/não finitas/negativas/booleanas, velocidade zero e exclusão da primeira chamada. | Passou |
| US-COMP-002, 7 | Testes Node e Chromium exercitam troca de comparação, estado ativo com as mesmas linhas e resposta sem campo derivado, removendo vencedor e candidatos antigos. | Passou |
| US-COMP-002, 8 | Chromium: abertura por Enter, Tab até select com label Objetivo, foco computado de 3 px e mudança por setas/Enter. Resultado textual com role=status; inspeção do markup e testes Node validam nome acessível e mensagem. | Passou |
| US-COMP-002, 9 | Função pura não modifica entrada; teste de UI confirma mudança de objetivo sem fetch. Chromium usou fetch substituído por respostas sintéticas e não executou POST, inferência, download ou chamada externa. | Passou |

## Execuções

- `python3 -m unittest discover -s tests -q`: **142 testes, 26,045 s, OK**. Inclui 15 novos testes backend e 3 de interface.
- `node --check web/app.js`: passou.
- `git diff --check`: passou.
- Contrato OpenAPI e export JSON, CSV inalterado, recálculo fora do lock e histórico sem persistir o campo derivado: testes de integração passaram.
- Teste exploratório com Python Playwright já instalado e Chromium **159.0.8154.6**: nove verificações passaram, sem erros de página. Usou HTML/CSS e app.js reais, dados sintéticos em memória e nenhuma conexão com Ollama. A seleção padrão foi geração; a preferência por latência permaneceu após mudar a comparação.

O Chromium padrão esperado pela instalação Python estava ausente; foi usado um binário Chromium já instalado. Nenhuma dependência ou navegador foi baixado. O script exploratório temporário está em `/tmp/ollama-comp013-browser-qa.py`; os testes reproduzíveis da entrega estão em `tests/test_performance_indication.py` e `tests/test_performance_indication_ui.py`.

## Limites

O teste real de navegador isolou o app.js e sua área de resultados; não validou toda a integração entre os demais scripts, instalação PWA, Windows ou Docker. O uso com leitor de tela foi verificado pelo contrato semântico (label, select nativo, role=status e texto), sem executar um leitor de tela assistivo. Não foram avaliadas qualidade de modelos, inferência real ou significância estatística, que estão fora destas histórias.

Não houve commit ou push nesta validação.
