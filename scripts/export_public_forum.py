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
            boards[topic] = clean(unescape(re.sub('<[^>]+>', '', board[1]))) if board else 'Other'
        author = re.findall(r'title="View the profile of ([^"]+)"', before.split('id="subject_')[-1])
        header, _, body = after.split('id="subject_', 1)[0].partition('<div class="post">')
        date = DATE.search(header)
        parser = PublicText()
        parser.feed('<div class="post">' + body)
        text = clean('\n'.join(line.strip() for line in ''.join(parser.parts).splitlines() if line.strip()))
        if not text or text == '[removed]':
            continue
        topics[topic].append(dict(
            title=clean(archive.titles[topic]), category=boards[topic],
            href=f'/forum/?topic={topic}#subject_{message}', body=text,
            author=clean(unescape(author[-1])) if author else 'Guest',
            date=date[0] if date else ''))
    return topics


def render(title, content):
    html = document(escape(title), content)
    html = html.replace('href="/forum/topics"', 'href="/forum/topics/"')
    html = html.replace('action="/forum/topics"', 'action="/forum/topics/"')
    return html.replace('<title>', '<meta name="viewport" content="width=device-width,initial-scale=1">'
                        '<meta name="robots" content="noindex"><title>', 1).encode()


def export(topics):
    groups = defaultdict(list)
    documents = []
    for topic, posts in sorted(topics.items(), key=lambda pair: pair[1][0]['title'].casefold()):
        posts.sort(key=lambda post: int(post['href'].split('_')[-1]))
        documents.extend(posts)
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
"""
    boards = ''.join(f'<details open><summary>{escape(name)} ({len(items)})</summary>'
                     f'<ul>{"".join(items)}</ul></details>' for name, items in sorted(groups.items()))
    files['index.html'] = render('Quest Online forum archive', search_form() +
        f'<main><p>{len(topics)} saved discussions from the Internet Archive. Some replies are missing. '
        'Posts belong to their original authors.</p>' + boards + '</main>'
        '<script type="module" src="/forum/reader.js"></script>')
    files['topics/index.html'] = render('Saved forum topics', search_form() +
        '<section><h2>Matching posts</h2><p role="status"></p><ol id="results"></ol></section>'
        '<script type="module" src="/forum/search.js"></script><h2>Browse by board</h2>' + boards)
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
    topics = discussions(Archive(root, include_partial=False))
    if not topics:
        parser.error('No readable topics in latest')
    print(f'{len(topics)} topics and {sum(map(len, topics.values()))} posts to refresh in {OUTPUT}')
    if args.apply:
        if not shutil.which('docfind'):
            parser.error('Install docfind 0.5.1 on PATH')
        export(topics)


if __name__ == '__main__':
    main()
