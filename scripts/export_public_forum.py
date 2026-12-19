"""Export the latest public forum text to web/forum. Preview unless --apply."""
import argparse
from collections import defaultdict
from functools import lru_cache
from html import escape, unescape
from pathlib import Path
import re
import shutil

from serve_forum import Archive, PostText, document, read_page, search_assets, search_form

OUTPUT = Path(__file__).resolve().parents[1] / 'web/forum'
BOARD = re.compile(r'<a [^>]*href="[^"]*?board[,=]\d+\.\d+[^"]*"[^>]*>(.*?)</a>', re.I)
DATE = re.compile(r'\b[A-Z][a-z]+ \d{1,2}, (?:19|20)\d\d\b')
BOARD_ID = re.compile(r'board[,=](\d+)\.\d+')
BOARD_ROW = re.compile(r'<tr id="board_(\d+)"[^>]*>(.*?)</tr>', re.I | re.S)
PRIVATE = re.compile(
    r'/forum/\S+|\b\d{9,}\b|https?://\S+|www\.\S+|[\w.+-]+@[\w.-]+\.\w+|(?:\d{1,3}\.){3}\d{1,3}'
    r'|(?:\+?1[ .-]?)?\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}|\b[a-f0-9]{24,}\b'
    r'|(?:PHPSESSID|token|password|passwd|api_key)\s*[=:]\s*\S+', re.I)


def clean(text):
    return PRIVATE.sub('[removed]', text).strip()


class PublicText(PostText):
    def handle_starttag(self, tag, attrs):
        super().handle_starttag(tag, attrs)
        if self.depth and tag in ('br', 'div', 'p', 'li'):
            self.parts.append('\n')


def discussions(archive):
    page = lru_cache(maxsize=32)(read_page)
    topics = defaultdict(list)
    boards = {}
    for (kind, topic, target), path in archive.routes.items():
        if kind != 'topic' or not target.startswith('msg'):
            continue
        message = target[3:]
        html = page(path)
        before, _, after = html.partition(f'id="subject_{message}"')
        if topic not in boards:
            board = BOARD.search(html)
            board_id = BOARD_ID.search(html)
            boards[topic] = (board_id[1] if board_id else '',
                             clean(unescape(re.sub('<[^>]+>', '', board[1]))) if board else 'Other')
        author = re.findall(r'title="View the profile of ([^"]+)"', before.split('id="subject_')[-1])
        header, _, body = after.split('id="subject_', 1)[0].partition('<div class="post">')
        date = DATE.search(header)
        parser = PublicText()
        parser.feed('<div class="post">' + body)
        text = clean('\n'.join(line.strip() for line in ''.join(parser.parts).splitlines() if line.strip()))
        if not text or text == '[removed]':
            continue
        topics[topic].append(dict(
            title=clean(archive.titles[topic]), board_id=boards[topic][0], category=boards[topic][1],
            href=f'/forum/?topic={topic}#subject_{message}', body=text,
            author=clean(unescape(author[-1])) if author else 'Guest',
            date=date[0] if date else ''))
    return topics


def forum_boards(archive):
    """Read public board index details from the saved forum homepage."""
    home = read_page(archive.files['/forum/index.html'])
    boards = []
    for board_id, row in BOARD_ROW.findall(home):
        name_match = re.search(r'<a class="subject"[^>]*>(.*?)</a>', row, re.I | re.S)
        description_match = re.search(r'<td class="info"[^>]*>.*?<p>(.*?)</p>', row, re.I | re.S)
        stats_match = re.search(r'<td class="stats[^>]*>.*?<p>\s*(\d+) Posts\s*<br\s*/?>\s*(\d+) Topics', row, re.I | re.S)
        last_match = re.search(
            r'<td class="lastpost"[^>]*>.*?by\s*<a[^>]*>(.*?)</a>.*?topic,(\d+)\.msg\d+\.html[^>]*>(.*?)</a>.*?on\s+([^<]+)',
            row, re.I | re.S)
        if not name_match:
            continue
        strip = lambda value: clean(unescape(re.sub(r'<[^>]+>', ' ', value)))
        boards.append(dict(
            id=board_id, name=strip(name_match[1]),
            description=strip(description_match[1]) if description_match else '',
            posts=stats_match[1] if stats_match else '', topics=stats_match[2] if stats_match else '',
            last_author=strip(last_match[1]) if last_match else '',
            last_topic=last_match[2] if last_match else '',
            last_title=strip(last_match[3]) if last_match else '',
            last_date=strip(last_match[4]) if last_match else ''))
    return boards


def render(title, content):
    html = document(escape(title), content)
    html = html.replace('href="/forum/topics"', 'href="/forum/topics/"')
    html = html.replace('action="/forum/topics"', 'action="/forum/topics/"')
    return html.replace('<title>', '<meta name="viewport" content="width=device-width,initial-scale=1">'
                        '<meta name="robots" content="noindex"><title>', 1).encode()


def export(topics, boards):
    groups = defaultdict(list)
    documents = []
    for topic, posts in sorted(topics.items(), key=lambda pair: pair[1][0]['title'].casefold()):
        posts.sort(key=lambda post: int(post['href'].split('_')[-1]))
        documents.extend({key: value for key, value in post.items() if key != 'board_id'} for post in posts)
        title = escape(posts[0]['title'])
        groups[posts[0]['category']].append(
            f'<li><a href="/forum/?topic={topic}">{title}</a> ({len(posts)})</li>')
    files = {name.removeprefix('/forum/'): data for name, (data, _) in search_assets(documents).items()}
    files['forum-preview.css'] = Path(__file__).with_name('forum_preview.css').read_bytes() + b"""
main { overflow-wrap: anywhere; }
summary { font-size: 1.2em; font-weight: bold; cursor: pointer; margin-top: 1em; }
article { margin: 1rem 0; padding: 1rem; background: var(--surface); border-radius: 8px; }
article:target { outline: 2px solid var(--link); }
article p { white-space: pre-wrap; }
article header { border-bottom: 1px solid var(--border); padding-bottom: .5rem; }
body { max-width: 90%; margin: 1.5rem auto; font: 16px/1.5 system-ui, sans-serif; }
.forum-layout { max-width: none; margin: 1.5rem auto; }
.forum-category { margin-top: 1.5rem; }
.forum-category > h2 { margin: 0; padding: .7rem 1rem; background: var(--surface); border-bottom: 2px solid var(--border); }
.forum-board { display: grid; grid-template-columns: minmax(16rem, 2fr) minmax(10rem, .8fr) minmax(17rem, 1.2fr); gap: 1rem; align-items: center; margin: 0; padding: 1rem; border-bottom: 1px solid var(--border); border-radius: 0; }
.forum-board h3 { margin: 0; }
.forum-board p { margin: .3rem 0 0; }
.forum-board-stats small { display: block; }
.forum-board-last { font-size: .95em; }
.forum-board details { grid-column: 1 / -1; }
.forum-board details ul { columns: 2; }
.saved-discussions { margin-top: 2rem; }
@media (max-width: 760px) { .forum-board { grid-template-columns: 1fr 1fr; } .forum-board-last { grid-column: 1 / -1; } .forum-board details { grid-column: 1 / -1; } .forum-board details ul { columns: 1; } }
"""
    topic_lists = ''.join(f'<details><summary>{escape(name)} ({len(items)} saved discussions)</summary>'
                          f'<ul>{"".join(items)}</ul></details>' for name, items in sorted(groups.items()))
    saved_boards = defaultdict(list)
    for topic, posts in topics.items():
        saved_boards[posts[0]['board_id']].append((topic, posts[0]['title'], len(posts)))
    board_rows = []
    for board in boards:
        saved = saved_boards.get(board['id'], [])
        discussion_links = ''.join(
            f'<li><a href="/forum/?topic={topic}">{escape(title)}</a> ({count} saved replies)</li>'
            for topic, title, count in sorted(saved, key=lambda item: item[1].casefold()))
        if board['last_title']:
            if board['last_topic'] in topics:
                last_link = f'<a href="/forum/?topic={board["last_topic"]}">{escape(board["last_title"])}</a>'
            else:
                last_link = f'<span>{escape(board["last_title"])} <small>[not saved]</small></span>'
            last_post = (f'<span>Last post by {escape(board["last_author"])} in {last_link}'
                         f' on {escape(board["last_date"])}</span>')
        else:
            last_post = 'No last post recorded'
        board_rows.append(
            f'<article class="forum-board"><div class="forum-board-info">'
            f'<h3><a href="/forum/board/{board["id"]}/">{escape(board["name"])}</a></h3>'
            f'<p>{escape(board["description"])}</p></div>'
            f'<div class="forum-board-stats">{board["posts"]} posts<br>{board["topics"]} topics'
            f'<small>{len(saved)} discussions saved here</small></div>'
            f'<div class="forum-board-last">{last_post}</div>'
            f'<details><summary>Browse saved discussions ({len(saved)})</summary>'
            f'<ul>{discussion_links}</ul></details></article>')
        board_page = render(board['name'] + ' · Quest Online forum archive',
            f'<main class="forum-layout"><p><a href="/forum/">Quest General</a> / {escape(board["name"])}</p>'
            f'<p>{escape(board["description"])}</p>'
            f'<p>{board["posts"]} posts · {board["topics"]} topics at capture; '
            f'{len(saved)} discussions have saved text.</p><ul>{discussion_links}</ul>'
            '<p><a href="/forum/">Back to forum index</a></p></main>')
        files[f'board/{board["id"]}/index.html'] = board_page
    files['index.html'] = render('Quest - Free Online RPG', search_form() +
        f'<main class="forum-layout">'
        f'<p>{len(topics)} discussions with saved text from the Internet Archive. '
        'Board totals below are from the archived forum homepage; not all posts were captured. '
        'Posts belong to their original authors.</p><section class="forum-category"><h2>Quest General</h2>'
        f'{"".join(board_rows)}</section><section class="saved-discussions"><h2>Browse saved discussions</h2>'
        f'{topic_lists}</section></main>'
        '<script type="module" src="/forum/reader.js"></script>')
    files['topics/index.html'] = render('Saved forum topics', search_form() +
        '<section><h2>Matching posts</h2><p role="status"></p><ol id="results"></ol></section>'
        '<script type="module" src="/forum/search.js"></script><h2>Browse by board</h2>' + topic_lists)
    for name, data in files.items():
        target = OUTPUT / name
        if not target.resolve().is_relative_to(OUTPUT.resolve()) or target.is_symlink():
            raise ValueError('Unexpected export path')
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path, help='Local wayback-downloads directory')
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    root = args.directory.resolve()
    if not (root / 'latest/www.questrpg.org/forum/index.html').is_file() or OUTPUT.is_symlink():
        parser.error('Check the latest archive root and web/forum output directory')
    archive = Archive(root, include_partial=False)
    topics = discussions(archive)
    if not topics:
        parser.error('No readable topics in latest')
    boards = forum_boards(archive)
    if not boards:
        parser.error('No public forum boards found on the saved homepage')
    print(f'{len(topics)} topics and {sum(map(len, topics.values()))} posts to refresh in {OUTPUT}')
    if args.apply:
        if not shutil.which('docfind'):
            parser.error('Install docfind 0.5.1 on PATH')
        export(topics, boards)


if __name__ == '__main__':
    main()
