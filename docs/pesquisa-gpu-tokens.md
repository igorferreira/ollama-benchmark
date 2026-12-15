# Pesquisa — bases de GPU × tokens por segundo

Pesquisa realizada em 10/12/2026 pelo DevSquad, em duas frentes paralelas. Registro das páginas consultadas naquela rodada; não representa teste próprio dos equipamentos ou validação de importadores.

## Decisão de escopo do usuário

Salvar a pesquisa e especificar um link para o usuário consultar placas com desempenho superior à sua. **Preço e fonte de alimentação estão fora do escopo.** A entrega atual é documental; não implementa o link nem integra bases externas.

Recomendação: usar **[LocalScore](https://www.localscore.ai/)** como destino inicial. A consulta é manual e independente da análise opcional por IA. O aplicativo não precisa enviar hardware, resultados, prompts ou chaves ao site. Não prometer identificar automaticamente uma placa melhor.

## Fontes encontradas

| Fonte | Evidência encontrada | Uso e limites |
| --- | --- | --- |
| [LocalScore](https://www.localscore.ai/) | [Metodologia](https://www.localscore.ai/about): processamento do prompt, geração e tempo até o primeiro token; testes com llamafile, NVIDIA, AMD, Apple Silicon e CPU; uma GPU por teste. [Repositório](https://github.com/cjpais/LocalScore) documenta dumps SQLite semanais. | Destino recomendado para link. API pública de consulta aparece como trabalho futuro no README consultado. Licença do projeto não comprova automaticamente licença específica de todos os dados comunitários. |
| [Local LLM Advisor](https://localllmadvisor.com/leaderboard.html) | Tabela e CSV por hardware, modelo e classe de quantização, com velocidades e quantidade de medições. [Fontes e termos](https://localllmadvisor.com/data-sources.html) distinguem dados próprios e de terceiros. | Alternativa para consulta. Dados próprios/curados declaram CC BY 4.0; registros de terceiros mantêm condições originais. Classes amplas de quantização não garantem equivalência exata. |
| [RigBase](https://huggingface.co/datasets/rigbase/rigbase-local-llm-benchmarks) | Dataset CSV/JSON com atribuição das fontes e licença declarada CC BY 4.0. [Downloads](https://getrigbase.com/data/). | Possibilidade futura, fora da história atual. Distinguir campos medidos de estimados, inclusive TTFT; agregação não equivale a repetir os testes. |
| [VRAMNeeded — velocidade](https://vramneeded.com/speed/) | Tabela GPU/modelo/quantização/runtime com velocidades e fontes por linha. | Complemento de consulta. A [API pública](https://vramneeded.com/developers/) pesquisada fornece capacidade de VRAM e catálogo, não a tabela de tokens/s. [Feed licenciado](https://vramneeded.com/licensing/) é modalidade separada. |
| [llama.cpp — CUDA scoreboard](https://github.com/ggml-org/llama.cpp/discussions/15013) | Resultados comunitários com configuração, build, processamento e geração separados. | Fonte primária para conferir resultados. Seleção de resultados recentes/melhores não representa média de todas as placas. Sem API dedicada confirmada. |
| [DataRoot Labs](https://datarootlabs.com/benchmarks/language/hardware/llm-inference) | Tabela com GPU, modelo, quantização, runtime/build e referências das medições. | Link complementar; API e licença de redistribuição não confirmadas. |
| [Poor Paul's Benchmark](https://poorpaul.dev/) | [Dataset JSONL](https://huggingface.co/datasets/paulplee/ppb-results) com contexto, quantização, concorrência e backend. | Cobertura concentrada. Pesquisa encontrou divergência entre metadado MIT e texto CC BY 4.0 para dados; esclarecer antes de reutilizar. |
| [GPU-Benchmarks-on-LLM-Inference](https://github.com/XiongjieDai/GPU-Benchmarks-on-LLM-Inference) | Tabelas públicas com modelos, quantizações, múltiplas GPUs e contextos. | Parte central é histórica, de maio/2024. Sem licença específica dos dados confirmada. |
| [Puget Systems — análise RTX 5090/5080](https://www.pugetsystems.com/labs/articles/nvidia-geforce-rtx-5090-amp-5080-ai-review/) | Análise editorial com configuração e testes de inferência. | Referência complementar datada, não base dinâmica nem garantia para outros modelos. |
| [tokenspersecond.ai](https://tokenspersecond.ai/leaderboard) | Resultados comunitários e filtros de hardware, modelo e runtime; [descrição do projeto](https://tokenspersecond.ai/about). | Evidências submetidas pela comunidade. Não confirmamos acesso automatizado ou licença de reutilização; página de termos de dados não pôde ser lida pela ferramenta. |

## Como interpretar GPU × tokens/s

Não existe velocidade universal por placa. Comparações dependem de modelo e versão, quantização, contexto, backend/build, quantidade de GPUs, offload, concorrência e decodificação especulativa. Separar processamento do prompt de geração de saída. Capacidade de VRAM e velocidade são características diferentes.

A consulta permite procurar alternativas com resultados melhores em testes semelhantes. Não multiplicar o resultado local pela razão entre GPUs de ensaios diferentes. A GPU detectada pelo aplicativo também não comprova, sozinha, qual dispositivo o Ollama utilizou.

Não copiamos números de desempenho para uma tabela local: isso criaria aparência de equivalência entre ensaios distintos. Fontes podem mudar, ficar indisponíveis ou conter erros; preservar links para a metodologia e para os resultados originais.

## Entrega proposta

- Um link estático e identificado como externo no painel de ambiente/GPU.
- Consulta disponível sem benchmark concluído, chave de API ou GPU reconhecida.
- Nenhuma consulta automática, scraping, importação de dataset ou envio de resultados.
- Nenhuma análise de preço, fonte de alimentação ou compatibilidade física; nenhum fluxo de compra.
- Conteúdo editorial de terceiros não é controlado pelo aplicativo.

História do PO: [US-GPU-001 — Consultar benchmarks públicos](historias/US-GPU-001-consultar-benchmarks.md).

## Verificação e limites

Pesquisa documental na Internet, com resultados das duas frentes consolidados. Não baixamos bases, executamos benchmarks, testamos APIs ou auditamos todas as linhas dos agregadores. Licença declarada e acesso público não são validação da qualidade das medições. Integração de dados permanece fora do escopo autorizado desta história.
