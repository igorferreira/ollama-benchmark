# DOC-011 — Guia visual da interface no README

## Demanda e escopo

Permitir que desenvolvedores conheçam a aparência e a finalidade das áreas do aplicativo antes de executá-lo. Alteração exclusivamente documental: README, índice da documentação e imagens em `docs/images/`. Não há mudança de comportamento, contrato HTTP ou arquitetura.

## Critérios de aceite

- O README apresenta uma captura geral perto do início.
- Cada área possui uma captura legível, texto alternativo e explicação dos controles.
- A cobertura inclui ambiente, conexão/modelos, configuração, biblioteca de pedidos, resultados/histórico, instrumentação/prévia, acumulado de tokens, execuções individuais, respostas/erros, FAQ e instalação PWA.
- Links e imagens usam caminhos relativos presentes no checkout e distribuíveis pelo Git.
- Hardware, hostname, modelos, datas, respostas, histórico e métricas das capturas são sintéticos e identificados como demonstração.
- Métricas demonstrativas não são apresentadas como evidência de desempenho nem de geração no Ollama.

## Produção das capturas

Capturas em navegador Chromium, viewport de 1440 × 1080, tema claro. A visão geral usa a página inteira; áreas usam recortes da interface renderizada. A FAQ mostra a primeira tela; respostas mostram a primeira execução. A tabela individual mantém a rolagem horizontal original.

O servidor HTTP e os arquivos HTML/CSS/JavaScript são os do checkout. Um servidor temporário separado, em loopback, recebeu substitutos em memória para catálogo, estado, histórico e ambiente. Não houve consulta ao inventário real, leitura/gravação do histórico pessoal ou geração no Ollama. O script temporário não integra o runtime nem acrescenta dependências ao projeto.

Para atualizar as imagens, repita a captura com dados sintéticos, preserve os nomes relativos usados no README e revise imagem e legenda juntas. Não use capturas da sessão pessoal. Os limites de privacidade seguem [PRIVACY.md](../../PRIVACY.md#resumo-dinâmico-e-fingerprint).

## Verificação

Conferir assinatura e dimensões dos PNGs, resolução dos links relativos, presença de texto alternativo e cobertura das áreas. Revisar visualmente as imagens e confrontar as legendas com a interface atual. Não é necessário executar benchmarks ou a suíte funcional para esta alteração documental; as capturas não homologam Windows, Docker, PWA instalada ou desempenho real.

Verificação realizada em 17/11/2026: 12 PNGs revisados visualmente, assinaturas/dimensões/CRCs válidos, 12 textos alternativos presentes, 11 áreas expansíveis balanceadas, links locais resolvidos e imagens fora das regras de exclusão do Git. `git diff --check` passou. O conjunto de imagens ocupa aproximadamente 1,1 MiB. O servidor temporário de captura foi encerrado.

Revisão independente da DevSquad: **APROVADO**, sem achados bloqueantes de cobertura, legibilidade, links ou privacidade. A aprovação limita-se à documentação e às capturas.
