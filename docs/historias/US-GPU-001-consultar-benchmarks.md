# US-GPU-001 — Consultar benchmarks públicos de GPUs

Data: 10/12/2026. Responsável: DevSquad PO. Prioridade: P1, próxima melhoria de consulta de hardware.

Estado: **especificada; não implementada**.

## PRD resumido

A pessoa que mede modelos locais quer consultar placas com desempenho superior ao da sua em testes públicos. O aplicativo deve facilitar essa consulta com um link externo, sem assumir a responsabilidade por recomendar uma compra ou calcular um ganho de desempenho.

Público: usuários do Ollama Benchmark interessados em comparar GPUs para inferência local. Valor: reduzir o esforço para encontrar uma referência de desempenho, mantendo o aplicativo simples e independente de serviços externos.

Fonte escolhida para o MVP: [LocalScore](https://www.localscore.ai/). Fundamentação e alternativas estão na [pesquisa GPU × tokens/s](../pesquisa-gpu-tokens.md).

Indicadores de aceite: link encontrado no painel de ambiente, acesso por teclado, destino correto e funcionamento do benchmark preservado. Não adicionar analytics ou métricas de cliques.

## História de usuário

**Como** usuário que executa modelos locais,
**quero** abrir uma referência pública de desempenho de GPUs a partir do painel de ambiente,
**para** consultar placas que possam superar a minha nos cenários de inferência que me interessam.

## Escopo do MVP

- Um link estático para `https://www.localscore.ai/`, próximo à informação de GPU no painel **Ambiente da execução**, visível sem expandir os detalhes.
- Rótulo: **Consultar benchmarks de GPUs no LocalScore**.
- Indicação visível e acessível: **Site externo · abre em nova aba**.
- Aviso próximo: **Compare o mesmo modelo, quantização e contexto. Os resultados externos não garantem o desempenho no seu computador.**
- Disponibilidade independente da identificação de GPU, conexão com Ollama, execução de benchmark ou configuração de IA.
- Consulta manual: o usuário localiza seu hardware e as alternativas no site externo. O link não aplica filtros nem transmite dados do aplicativo.

O painel existente informa que a GPU identificada pode pertencer ao ambiente do backend e não comprova qual GPU o Ollama utiliza. Essa distinção deve permanecer.

## Critérios de aceite em BDD

### CA-01 — Descoberta e destino

**Dado** que o usuário abriu a página principal,
**quando** visualizar o painel Ambiente da execução,
**então** encontrará o link e o aviso definidos acima próximos à informação de GPU, sem expandir detalhes,
**e** o endereço será exatamente `https://www.localscore.ai/`.

### CA-02 — Uso sem dados ou chave

**Dado** que a GPU aparece como “Não informado”, o Ollama está indisponível e nenhum benchmark foi executado,
**quando** o usuário consultar o painel,
**então** o link continuará visível e habilitado,
**e** seu uso não exigirá chave de API, configuração de IA ou execução prévia.

### CA-03 — Acessibilidade e preservação da página

**Dado** que o usuário navega por teclado,
**quando** alcançar o link,
**então** haverá foco visível e nome acessível com identificação do destino e da abertura em nova aba,
**e**, ao ativá-lo, a página local permanecerá aberta, com seu formulário e resultados preservados.

O link deve ter `target="_blank"` e `rel="noopener noreferrer"` como critérios verificáveis de abertura externa.

### CA-04 — Nenhum envio automático

**Dado** que o usuário apenas abriu ou atualizou a página local,
**quando** não tiver acionado o link,
**então** esse recurso não fará requisições ao LocalScore nem carregará conteúdo remoto.

**Dado** que o usuário aciona o link,
**quando** a navegação externa ocorrer,
**então** o endereço não conterá hardware, hostname, prompt, resultados ou credenciais em parâmetros ou fragmentos,
**e** o aplicativo não enviará esses dados por outro mecanismo.

### CA-05 — Independência do serviço externo

**Dado** que o LocalScore está indisponível ou o computador não tem internet,
**quando** o usuário acionar o link,
**então** uma eventual falha ficará na aba externa,
**e** o aplicativo local continuará permitindo seus fluxos normais, sem aguardar o site nem apagar resultados.

### CA-06 — Limites da comparação

**Dado** que o usuário consulta o recurso,
**quando** lê o conteúdo apresentado pelo aplicativo,
**então** verá a orientação sobre modelo, quantização e contexto,
**e** não verá promessa de ganho, ranking personalizado, indicação de compra, preço ou recomendação de fonte de alimentação.

## Fora do escopo

- Preços, orçamento, custo-benefício, lojas e ofertas.
- Fonte de alimentação, consumo energético e compatibilidade física.
- Recomendação automática de compra ou de uma GPU específica.
- API externa, scraping, download/importação de bases, filtros automáticos ou comparação calculada.
- IA, chave de provedor, upload de benchmarks ou persistência de dados novos.
- Controle sobre anúncios, preços ou conteúdo editorial que o site terceiro venha a exibir.

Nenhuma fase adicional é necessária para entregar esta história. Integrações e recomendações automáticas permanecem fora da demanda atual.

## Evidência exigida na entrega futura

Verificar localização, rótulo, aviso, URL, abertura segura, teclado/foco e comportamento com GPU desconhecida. Conferir que não há requisição externa automática ou parâmetros com dados locais. A implementação e sua validação funcional continuam pendentes; este documento não comprova entrega de código.
