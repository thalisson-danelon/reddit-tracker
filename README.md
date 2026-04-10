# Reddit Tracker

Projeto de estudo para coletar posts relevantes do Reddit e exibi-los em um dashboard React.

## O que existe hoje

- `execution/fetch_reddit_posts.py`: busca posts de `r/n8n` e `r/automation`, calcula engajamento e gera os arquivos intermediarios.
- `execution/logger.py`: centraliza logs em `automation.log`.
- `directives/fetch_top_reddit_posts.md`: diretriz operacional da automacao.
- `dashboard/`: interface React criada com Vite para visualizar os posts por aba.
- `.tmp/reddit_top_posts.json`: saida estruturada consumida pelo dashboard.
- `.tmp/reddit_top_posts.md`: versao legivel dos resultados.

## Estrutura

```text
.tmp/         arquivos intermediarios gerados pela automacao
directives/   instrucoes operacionais
execution/    scripts Python
dashboard/    app React + Vite
docs/         specs e planos de trabalho
```

## Como executar a automacao

Na raiz do projeto:

```powershell
python execution/fetch_reddit_posts.py
```

Os resultados sao atualizados em:

- `.tmp/reddit_top_posts.json`
- `.tmp/reddit_top_posts.md`
- `automation.log`

## Como executar o dashboard

Dentro de `dashboard/`:

```powershell
npm install
npm run dev
```

Para gerar build de producao:

```powershell
npm run build
```

## Fluxo atual

1. O script Python coleta os posts e salva os dados em `.tmp/`.
2. O dashboard le `dashboard/public/data.json`.
3. Quando necessario, copie o JSON gerado para o frontend:

```powershell
Copy-Item '.tmp\reddit_top_posts.json' -Destination 'dashboard\public\data.json' -Force
```

## Observacoes

- O dashboard possui um endpoint local de refresh via Vite em desenvolvimento.
- A coleta depende do Reddit responder sem bloqueio temporario de rate limit.
- O projeto esta organizado como ambiente de estudo, nao como produto final.
