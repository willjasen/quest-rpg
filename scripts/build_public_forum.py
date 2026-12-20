"""Generate the static public forum from a sanitized local source; preview unless --apply."""

from __future__ import annotations

import argparse
from collections import defaultdict
from html import escape
import json
from pathlib import Path
import re

from serve_forum import THEME_TAG, search_assets, search_form


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / 'wayback/forum-source.json'
OUTPUT = ROOT / 'web/forum'
PRIVATE = re.compile(
    r'/forum/\S+|\b\d{9,}\b|https?://\S+|www\.\S+|[\w.+-]+@[\w.-]+\.\w+|'
    r'(?:\d{1,3}\.){3}\d{1,3}|(?:\+?1[ .-]?)?\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}|'
    r'\b[a-f0-9]{24,}\b|(?:PHPSESSID|token|password|passwd|api_key)\s*[=:]\s*\S+', re.I)


def clean(value: str) -> str:
    return PRIVATE.sub('[removed]', value).strip()


def load_source(path: Path) -> tuple[list[dict], list[dict], dict]:
    source = json.loads(path.read_text(encoding='utf-8'))
    boards = source.get('boards')
    posts = source.get('posts')
    forum_stats = source.get('forum_stats')
    if not isinstance(boards, list) or not isinstance(posts, list) or not boards or not posts:
        raise ValueError('source must contain non-empty boards and posts arrays')
    if not isinstance(forum_stats, dict) or not all(
            isinstance(forum_stats.get(key), int) for key in ('posts', 'topics', 'members')):
        raise ValueError('source must include archived forum_stats posts, topics, and members totals')
    board_ids = {str(board['id']) for board in boards}
    if len(board_ids) != len(boards):
        raise ValueError('board IDs must be unique')
    for post in posts:
        if not all(isinstance(post.get(key), str) for key in ('title', 'category', 'href', 'body', 'author', 'date')):
            raise ValueError('each post must contain title, category, href, body, author, and date strings')
        if not post['href'].startswith('/forum/?topic='):
            raise ValueError('post links must stay inside the local forum')
        post['title'] = clean(post['title'])
        post['body'] = clean(post['body'])
        post['author'] = clean(post['author'])
        post['date'] = clean(post['date'])
    return boards, posts, forum_stats


def page(title: str, body: str) -> bytes:
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<meta name="robots" content="noindex">'
            f'<title>{escape(title)}</title>{THEME_TAG}'
            '<link rel="stylesheet" href="/forum/forum-preview.css"></head><body>'
            '<nav aria-label="Archive navigation"><a href="/forum/">Forum home</a> '
            '<a href="/forum/topics/">Browse saved topics</a> '
            '<button type="button" id="theme-toggle">Theme</button></nav>'
            f'{body}</body></html>').encode('utf-8')


def board_slug(board: dict) -> str:
    return f"/forum/board/{int(board['id'])}/"


def build_files(boards: list[dict], posts: list[dict], forum_stats: dict) -> dict[str, bytes]:
    by_board: dict[str, list[dict]] = defaultdict(list)
    topics: dict[str, list[dict]] = defaultdict(list)
    for post in posts:
        by_board[post['category']].append(post)
        match = re.search(r'topic=(\d+)', post['href'])
        if match:
            topics[match.group(1)].append(post)

    rows = []
    board_pages = {}
    for board in boards:
        name = clean(board['name'])
        saved = by_board[name]
        saved_topics = {re.search(r'topic=(\d+)', item['href'])[1] for item in saved
                        if re.search(r'topic=(\d+)', item['href'])}
        last_topic = str(board.get('last_topic') or '')
        last_link = (f'<a href="/forum/?topic={escape(last_topic)}">{escape(clean(board["last_title"]))}</a>'
                     if last_topic in topics else f'{escape(clean(board["last_title"]))} '
                     '<small>[missing]</small>')
        rows.append(
            f'<article class="forum-board"><div class="forum-board-info">'
            f'<a class="board-name" href="{board_slug(board)}">{escape(name)}</a>'
            f'<p>{escape(clean(board["description"]))}</p></div>'
            f'<div class="forum-board-stats">{int(board["posts"])}<br>Posts<br>'
            f'{int(board["topics"])}<br>Topics</div>'
            f'<div class="forum-board-last"><strong>Last post by {escape(clean(board["last_author"]))}</strong>'
            f'<br>in {last_link}<br>on {escape(clean(board["last_date"]))}</div></article>')

        listings = []
        seen = set()
        for post in saved:
            match = re.search(r'topic=(\d+)', post['href'])
            if not match or match[1] in seen:
                continue
            seen.add(match[1])
            listings.append((post['title'].casefold(), match[1], post['title'], len(topics[match[1]])))
        listing_html = ''.join(
            f'<li><a href="/forum/?topic={topic}">{escape(title)}</a> '
            f'({count} saved replies)</li>'
            for _, topic, title, count in sorted(listings))
        board_body = (f'<main><p class="breadcrumbs"><a href="/forum/">Quest General</a> / '
                      f'{escape(name)}</p><h1>{escape(name)} · Quest Online forum archive</h1>'
                      f'<p class="board-intro">{escape(clean(board["description"]))}</p>'
                      f'<p>{int(board["posts"])} posts · {int(board["topics"])} topics at capture; '
                      f'{len(saved_topics)} discussions have saved text.</p>'
                      f'<ul class="saved-topics">{listing_html}</ul>'
                      '<p><a href="/forum/">Back to forum index</a></p></main>'
                      '<script type="module" src="/forum/reader.js"></script>')
        board_pages[f'board/{int(board["id"])}/index.html'] = page(
            f'{name} · Quest Online forum archive', board_body)

    summary = (f'<section class="forum-info"><h2>Quest - Free Online RPG - Info Center</h2>'
               f'<h3>Forum Stats</h3><p>{forum_stats["posts"]:,} Posts in '
               f'{forum_stats["topics"]:,} Topics by {forum_stats["members"]:,} Members.</p>'
               f'<p>{len(topics)} discussions with saved text from the Internet Archive. '
               'Some replies are missing. Posts belong to their original authors.</p></section>')
    home = ('<main class="forum-layout"><ul class="breadcrumbs"><li>'
            '<a href="/forum/">Quest - Free Online RPG</a></li></ul>'
            '<section class="forum-category"><h1>Quest General</h1>'
            f'{"".join(rows)}</section>{summary}</main>'
            '<script type="module" src="/forum/reader.js"></script>')
    topic_catalog = defaultdict(list)
    for board in boards:
        entries = []
        seen = set()
        for post in by_board[board['name']]:
            match = re.search(r'topic=(\d+)', post['href'])
            if match and match[1] not in seen:
                seen.add(match[1])
                entries.append((post['title'].casefold(), match[1], post['title'], len(topics[match[1]])))
        topic_catalog[board['name']] = entries
    browse = ''.join(
        f'<h2>{escape(name)}</h2><ul>' + ''.join(
            f'<li><a href="/forum/?topic={topic}">{escape(title)}</a> ({count})</li>'
            for _, topic, title, count in sorted(items)) + '</ul>'
        for name, items in sorted(topic_catalog.items()))
    files = {
        'index.html': page('Quest Online forum archive',
                           search_form() + home),
        'topics/index.html': page('Saved forum topics', search_form() +
            '<main><h1>Matching posts</h1><p role="status"></p><ol id="results"></ol>'
            '<h2>Browse by board</h2>' + browse + '</main>'
            '<script type="module" src="/forum/search.js"></script>'),
        'posts.json': json.dumps(posts, ensure_ascii=False, separators=(',', ':')).encode('utf-8'),
        'reader.js': Path(__file__).with_name('forum_reader.js').read_bytes(),
        'search.js': Path(__file__).resolve().parents[1].joinpath('web/forum/search.js').read_bytes(),
        'forum-preview.css': Path(__file__).with_name('forum_preview.css').read_bytes(),
        **board_pages,
    }
    index = search_assets(posts)
    files['docfind.js'] = index['/forum/docfind.js'][0]
    files['docfind_bg.wasm'] = index['/forum/docfind_bg.wasm'][0]
    return files


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=DEFAULT_SOURCE,
                        help='sanitized forum-source.json file (default: wayback/forum-source.json)')
    parser.add_argument('--apply', action='store_true', help='write generated pages; default is preview')
    args = parser.parse_args()
    try:
        boards, posts, forum_stats = load_source(args.source.resolve())
        files = build_files(boards, posts, forum_stats)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        parser.error(str(error))
    print(f'{len(boards)} boards, {len(posts)} posts; '
          f'{len(files)} files ready for {OUTPUT}')
    if not args.apply:
        return
    output = OUTPUT.resolve()
    if OUTPUT.is_symlink() or output != OUTPUT or not output.is_relative_to(ROOT / 'web'):
        parser.error('refusing to write outside the repository web directory')
    for name, data in files.items():
        destination = OUTPUT / name
        if destination.is_symlink() or not destination.resolve().is_relative_to(OUTPUT):
            parser.error(f'refusing unexpected output path: {destination}')
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
    print('Forum pages generated.')


if __name__ == '__main__':
    main()
