# Reddit Card Link Fix Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fazer com que qualquer card do dashboard abra sempre o tópico original no Reddit, inclusive quando o post tiver imagem.

**Architecture:** A correção fica dividida em duas camadas. O scraper passa a exportar explicitamente o permalink do tópico em `post_url`, enquanto o frontend React deixa de usar o campo ambíguo `url` para navegação. Isso preserva a mídia do card e corrige o destino do clique sem heurísticas frágeis.

**Tech Stack:** Python, urllib, JSON, React, Vite

---

## Arquivos envolvidos

- Modify: `C:\studies\Reddit Tracker\execution\fetch_reddit_posts.py`
- Modify: `C:\studies\Reddit Tracker\dashboard\src\App.jsx`
- Verify: `C:\studies\Reddit Tracker\.tmp\reddit_top_posts.json`

### Task 1: Corrigir o contrato de dados do scraper

**Files:**
- Modify: `C:\studies\Reddit Tracker\execution\fetch_reddit_posts.py`
- Verify: `C:\studies\Reddit Tracker\.tmp\reddit_top_posts.json`

- [ ] **Step 1: Definir a verificação que precisa falhar no estado atual**

```python
import json

with open(".tmp/reddit_top_posts.json", "r", encoding="utf-8") as f:
    data = json.load(f)

sample = data["n8n"][0]
assert "post_url" in sample, sample
```

- [ ] **Step 2: Executar a verificação para confirmar a ausência do campo**

Run:

```powershell
@'
import json
with open(".tmp/reddit_top_posts.json", "r", encoding="utf-8") as f:
    data = json.load(f)
sample = data["n8n"][0]
assert "post_url" in sample, sample
'@ | python -
```

Expected: `AssertionError` mostrando que o JSON ainda não expõe `post_url`.

- [ ] **Step 3: Implementar a geração explícita do permalink**

Atualizar o trecho que monta cada post para usar o `permalink` do Reddit:

```python
permalink = post_data.get('permalink', '')
post_url = f"https://www.reddit.com{permalink}" if permalink else post_data.get('url')

post_obj = {
    'title': title,
    'url': post_url,
    'post_url': post_url,
    'score': score,
    'comments': num_comments,
    'engagement': engagement,
    'created_utc': created_utc,
    'author': author,
    'author_image': author_img,
    'description': desc,
    'image': image_url
}
```

- [ ] **Step 4: Regerar os dados e confirmar que o campo existe**

Run:

```powershell
python execution/fetch_reddit_posts.py
@'
import json
with open(".tmp/reddit_top_posts.json", "r", encoding="utf-8") as f:
    data = json.load(f)
sample = data["n8n"][0]
assert sample["post_url"].startswith("https://www.reddit.com/"), sample["post_url"]
print(sample["post_url"])
'@ | python -
```

Expected: o comando imprime um link começando com `https://www.reddit.com/`.

- [ ] **Step 5: Commit**

```bash
git add execution/fetch_reddit_posts.py .tmp/reddit_top_posts.json .tmp/reddit_top_posts.md
git commit -m "fix: export reddit post permalink for cards"
```

### Task 2: Fazer o card usar sempre o permalink do tópico

**Files:**
- Modify: `C:\studies\Reddit Tracker\dashboard\src\App.jsx`

- [ ] **Step 1: Definir a verificação que precisa falhar no estado atual**

O comportamento atual é este:

```jsx
<a href={post.url} target="_blank" rel="noreferrer" className="card" key={idx}>
```

A falha de design é usar um campo ambíguo para navegação, sem priorizar `post_url`.

- [ ] **Step 2: Implementar o destino correto do clique**

Substituir a âncora por:

```jsx
<a
  href={post.post_url || post.url}
  target="_blank"
  rel="noreferrer"
  className="card"
  key={idx}
>
```

- [ ] **Step 3: Verificar o build do frontend**

Run:

```powershell
npm run build
```

Workdir:

```text
C:\studies\Reddit Tracker\dashboard
```

Expected: build concluído com sucesso pelo Vite.

- [ ] **Step 4: Validar o contrato final usado pelo frontend**

Confirmar que o arquivo contém o fallback defensivo:

```powershell
Select-String -Path "C:\studies\Reddit Tracker\dashboard\src\App.jsx" -Pattern "post.post_url \\|\\| post.url"
```

Expected: uma ocorrência encontrada no `href` do card.

- [ ] **Step 5: Commit**

```bash
git add dashboard/src/App.jsx
git commit -m "fix: open reddit posts instead of media links"
```

## Self-review

- Cobertura da spec: o plano corrige o contrato do scraper e o uso do link no React, que eram os dois pontos previstos.
- Placeholders: não há `TODO`, `TBD` ou referências implícitas.
- Consistência: o campo definido no scraper e consumido no frontend tem o mesmo nome, `post_url`.
