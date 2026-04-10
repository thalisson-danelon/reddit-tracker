import urllib.request
import json
import time
import os
import html
import re
import sys
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from logger import get_logger

logger = get_logger('fetch_reddit_posts')


def get_user_avatar(author):
    if not author or author == 'Usuário Desconhecido':
        return None

    url = f"https://www.reddit.com/user/{author}/about.json"
    req = urllib.request.Request(
        url,
        headers={'User-Agent': f'DashScraper/1.0 (by u/admin_{int(time.time() % 100)})'}
    )

    try:
        res = urllib.request.urlopen(req, timeout=5)
        data = json.loads(res.read().decode('utf-8'))
        icon = data.get('data', {}).get('icon_img', '')
        if icon:
            # Remove parâmetros de formatação se a URL vier com query string.
            img_clean = html.unescape(icon)
            return img_clean.split('?')[0] if '?' in img_clean else img_clean
    except Exception as e:
        logger.warning(f"Falha ao buscar avatar de u/{author}: {e}")

    return None


def fetch_reddit_posts(subreddit, limit=30, days=7):
    # Alterado para buscar diretamente dos 'Top do Mês' do Reddit
    # para garantir que possamos garimpar posts de fallback caso não tenha virais nos últimos 7 dias
    url = f'https://www.reddit.com/r/{subreddit}/top.json?t=month&limit={limit}'
    headers = {
        'User-Agent': f'RedditDashboardScraper/1.0.0 (by u/admin_{int(time.time() % 100)})'
    }

    req = urllib.request.Request(url, headers=headers)
    try:
        res = urllib.request.urlopen(req, timeout=10)
        data = json.load(res)
    except Exception as e:
        logger.error(f"Error fetching {subreddit}: {e}")
        return []

    posts = data.get('data', {}).get('children', [])

    # Filter by time
    now_utc = time.time()
    max_age_seconds = days * 24 * 3600

    recent_posts = []
    older_posts = []

    for post in posts:
        post_data = post.get('data', {})
        created_utc = post_data.get('created_utc', 0)

        # Filtra os dados
        title = post_data.get('title')
        permalink = post_data.get('permalink', '')
        post_url = f"https://www.reddit.com{permalink}" if permalink else None
        score = post_data.get('score', 0)
        num_comments = post_data.get('num_comments', 0)
        engagement = score + num_comments
        author = post_data.get('author', 'Usuário Desconhecido')

        # Lógica para pegar APENAS imagens de alta resolução
        image_url = None

        try:
            # Tenta pegar versão de expansão de alta resolução do Reddit
            preview = post_data.get('preview', {})
            if preview.get('images'):
                hi_res = preview['images'][0]['source']['url']
                image_url = html.unescape(hi_res)
        except Exception:
            pass

        # Fallback para a URL real caso seja um post de imagem direta sem preview catalogado
        if not image_url:
            direta = post_data.get('url', '')
            if direta.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp')):
                image_url = direta

        selftext = post_data.get('selftext', '')

        # Tentar encontrar uma imagem listada DENTRO da descrição (selftext) se nada foi achado
        match = re.search(r'(https://preview\.redd\.it/[^\s\)\"]+)', selftext)
        if match and not image_url:
            image_url = html.unescape(match.group(1))

        # Descrição (selftext) limpa de links
        clean_text = re.sub(r'https://preview\.redd\.it/[^\s\)\"]+', '', selftext).strip()
        desc = clean_text[:180] + '...' if len(clean_text) > 180 else clean_text
        if not desc.strip():
            desc = "Conteúdo multimídia direto, confira o link no post com a comunidade."

        post_obj = {
            'title': title,
            'url': post_data.get('url'),
            'post_url': post_url,
            'score': score,
            'comments': num_comments,
            'engagement': engagement,
            'created_utc': created_utc,
            'author': author,
            'author_image': None,
            'description': desc,
            'image': image_url
        }

        if (now_utc - created_utc) <= max_age_seconds:
            recent_posts.append(post_obj)
        else:
            older_posts.append(post_obj)

    # Sort descending by engagement
    recent_posts.sort(key=lambda x: x['engagement'], reverse=True)
    older_posts.sort(key=lambda x: x['engagement'], reverse=True)

    final_posts = recent_posts[:5]
    if len(final_posts) < 5:
        final_posts.extend(older_posts[:(5 - len(final_posts))])

    for post in final_posts:
        post['author_image'] = get_user_avatar(post['author'])
        time.sleep(0.3)  # Prevenir bloqueio da API

    return final_posts


def main():
    subreddits = ['n8n', 'automation']
    results = {}

    for sub in subreddits:
        logger.info(f"Buscando posts para r/{sub}...")
        top_5 = fetch_reddit_posts(sub)
        if len(top_5) == 0:
            logger.error(f"Rede bloqueada ou sem resultados salvos para r/{sub}. Ignorando.")
            # Evita sobrecrever cache com array vazio
            continue

        results[sub] = top_5
        logger.info(f"--> {len(top_5)} posts processados com maior engajamento.")

    os.makedirs('.tmp', exist_ok=True)

    if not results:
        logger.error("Nenhum dado recuperado (Bloqueio Total). O JSON não será apagado.")
        return

    # Salva em JSON
    out_file_json = '.tmp/reddit_top_posts.json'
    with open(out_file_json, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=4, ensure_ascii=False)

    # Salva em Markdown para ficar legível (deliverable)
    out_file_md = '.tmp/reddit_top_posts.md'
    with open(out_file_md, 'w', encoding='utf-8') as f:
        f.write("# Top Posts da Semana (Reddit)\n\n")
        f.write("Posts mais engajados nos tópicos n8n e automação, calculados via (Upvotes + Comentários).\n\n")
        for sub in subreddits:
            f.write(f"## r/{sub}\n")
            for idx, p in enumerate(results.get(sub, [])):
                f.write(f"{idx + 1}. **{p['title']}**\n")
                f.write(f"   - Engajamento: {p['engagement']} (Score: {p['score']} | Comentários: {p['comments']})\n")
                f.write(f"   - Link: {p.get('post_url') or p['url']}\n\n")

    logger.info(f"Resultados salvos em {out_file_json} e {out_file_md}")


if __name__ == "__main__":
    main()
