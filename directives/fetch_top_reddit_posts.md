# Buscar e Extrair Top Posts do Reddit

**Objetivo:** Obter os 5 posts mais engajados da última semana referentes aos tópicos `n8n` e automação (`automation`), a partir dos 100 posts mais recentes publicados.

## Ferramenta/Script Recomendado
- O script `execution/fetch_reddit_posts.py` realiza o trabalho duro. Não escreva código para web scraping ao menos que o script esteja falhando permanentemente.

## Inputs
- **Subreddits:** `n8n`, `automation`
- **Tempo:** Últimos 7 dias.
- **Engajamento:** Soma total de Upvotes (Score) + Número de Comentários (Comments).

## Outputs
- O resultado será salvo no arquivo intermediário `.tmp/reddit_top_posts.json` para facilitar parse futuro ou integração.
- Uma versão amigável para leitura será gerada em `.tmp/reddit_top_posts.md`.

## Edge Cases e Tratamentos
- Se a API do Reddit retornar **HTTP 403 (Blocked) ou 429 (Too Many Requests)**:
  - O script faz requisições usando um header padrão `User-Agent` de navegador para contornar o bloqueio básico do Reddit. Tentar aguardar alguns segundos caso continue falhando.
- Caso existam menos que 5 posts criados num subreddit específico na última semana, o script trará apenas os que ele localizar e reportará o número encontrado.
- Se o tópico "automação" mudar no futuro, lembre-se que `r/automacao` não existe; usa-se a alternativa `r/automation`.
