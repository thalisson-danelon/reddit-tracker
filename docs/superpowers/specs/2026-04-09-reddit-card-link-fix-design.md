# Correção do destino dos cards de posts do Reddit

## Objetivo

Garantir que qualquer clique em um card do dashboard abra sempre o tópico original no Reddit, mesmo quando o post possuir imagem, vídeo ou outra mídia associada.

## Problema atual

O scraper exporta a URL principal do post usando o campo `url` retornado pelo Reddit. Em posts com mídia, esse campo pode apontar para a imagem ou para um link externo, e não para a página do tópico. Como o frontend usa esse campo diretamente no `href` do card, alguns cards abrem a mídia em vez do post.

## Abordagem escolhida

- Corrigir o contrato de dados na camada de execução.
- Exportar um campo explícito `post_url` com o permalink real do tópico no Reddit.
- Manter `image` apenas para renderização visual da mídia do card.
- Atualizar o React para usar `post_url` como destino do clique no card.
- Manter um fallback temporário para `url` no frontend apenas para compatibilidade defensiva com dados antigos.

## Impacto esperado

- Cards com ou sem imagem passam a abrir o tópico correto no Reddit.
- A mídia continua sendo exibida normalmente quando disponível.
- O JSON fica semanticamente mais claro para futuras evoluções do app.

## Fora de escopo

- Ajustes de layout, scraper de avatares ou regras de fallback de imagem.
- Mudanças no estilo visual do dashboard.

## Validação

- Regerar o JSON do scraper.
- Confirmar que os itens possuem `post_url`.
- Executar o build do dashboard.
- Verificar que o frontend usa `post_url` como destino do card.
