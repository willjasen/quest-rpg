"""Index the saved Quest forum. Pass --apply to serve on loopback."""
import argparse
import base64
import hashlib
import json
from functools import lru_cache
import subprocess
import tempfile
from html.parser import HTMLParser
from html import escape, unescape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import mimetypes
from pathlib import Path
import re
from urllib.parse import parse_qs, unquote, urlsplit

DOMAIN = re.compile(r'(?:https?:)?//(?:www\.)?questrpg\.org(?::80)?(?=/)', re.I)
SUBJECT = re.compile(r'id="subject_(\d+)"[^>]*>\s*<a [^>]*href="[^"]*?topic[,=](\d+)\.', re.I)
PAGE = re.compile(r'Pages:.*?\[<(?:b|strong)>(\d+)</', re.I)
ROUTE = re.compile(r'/forum/index\.php[/?](topic|board)[,=](\d+)\.(msg\d+|\d+)(?:\.html)?')
LINK = re.compile(r'(<a\b[^>]*?\bhref=")(/forum/index\.php[/?](?:topic|board)[,=]\d+\.(?:msg)?\d+(?:\.html)?)(#[^"]*)?("[^>]*>)(.*?)</a>', re.I | re.S)
NAV = '<nav aria-label="Archive navigation"><a href="/forum/">Forum home</a> <a href="/forum/topics">Browse saved topics</a> <button type="button" id="theme-toggle">Theme: Light</button></nav>'
THEME_SCRIPT = '''(() => {
  const savedMode = localStorage.getItem('forum-theme');
  let mode = ['light', 'dark'].includes(savedMode)
    ? savedMode
    : (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  const apply = () => {
    document.documentElement.dataset.theme = mode;
    const button = document.getElementById('theme-toggle');
    if (button) button.textContent = `Theme: ${mode[0].toUpperCase()}${mode.slice(1)}`;
  };
  apply();
  document.addEventListener('DOMContentLoaded', () => {
    apply();
    document.getElementById('theme-toggle').addEventListener('click', () => {
      mode = mode === 'light' ? 'dark' : 'light';
      localStorage.setItem('forum-theme', mode);
      apply();
    });
  });
})();'''
THEME_HASH = base64.b64encode(hashlib.sha256(THEME_SCRIPT.encode()).digest()).decode()
THEME_TAG = f'<script>{THEME_SCRIPT}</script>'
IMAGE = re.compile(r'<img\b[^>]*\bsrc="([^"]+)"[^>]*?/?>', re.I)
IMAGE_LINK = re.compile(r'<a\b[^>]*>\s*(<img\b[^>]*\bsrc="[^"]+"[^>]*?/?>)\s*</a>', re.I)


SEARCH_FORM = re.compile(r'<form\b[^>]*action="[^"]*action=search2[^"]*"[^>]*>.*?</form>', re.I | re.S)
SEARCH_LINK = re.compile(r'href="/forum/index\.php\?[^"]*action=search[^"]*"', re.I)


def search_form(query=''):
    return ('<form action="/forum/topics" method="get" role="search">'
            f'<input type="search" name="q" aria-label="Search saved forum" value="{escape(query)}" '
            'placeholder="Search posts, titles or topic numbers"> <button>Search</button></form>')


class PostText(HTMLParser):
    """Capture only the post div, including text within nested formatting."""

    def __init__(self):
        super().__init__()
        self.depth = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag == 'div' and (self.depth or dict(attrs).get('class') == 'post'):
            self.depth += 1

    def handle_endtag(self, tag):
        if tag == 'div' and self.depth:
            self.depth -= 1

    def handle_data(self, data):
        if self.depth:
            self.parts.append(data)


def build_search(archive):
    cached_page = lru_cache(maxsize=32)(read_page)
    documents = []
    for key, path in archive.routes.items():
        kind, topic, target = key
        if kind != 'topic' or not target.startswith('msg'):
            continue
        message = target[3:]
        fragment = cached_page(path).split(f'id="subject_{message}"', 1)[1].split('id="subject_', 1)[0]
        parser = PostText()
        parser.feed(fragment)
        body = ' '.join(' '.join(parser.parts).split())
        if body:
            documents.append(dict(title=archive.titles[topic], category='Forum',
                                  href=f'/forum/index.php/topic,{topic}.{target}.html#subject_{message}',
                                  body=body))
    archive.documents = documents
    return search_assets(documents)


def search_assets(documents):
    if not documents:
        return {}
    print(f'Building DocFind index for {len(documents)} posts', flush=True)
    with tempfile.TemporaryDirectory() as temp:
        source = Path(temp) / 'posts.json'
        output = Path(temp) / 'index'
        source.write_text(json.dumps(documents, ensure_ascii=False), encoding='utf-8')
        subprocess.run(['docfind', source, output], check=True)
        return {'/forum/docfind.js': ((output / 'docfind.js').read_bytes(), 'text/javascript'),
                '/forum/docfind_bg.wasm': ((output / 'docfind_bg.wasm').read_bytes(), 'application/wasm'),
                '/forum/search.js': (Path(__file__).with_name('forum_search.js').read_bytes(), 'text/javascript'),
                '/forum/posts.json': (source.read_bytes(), 'application/json')}


def document(title, content):
    return (f'<!doctype html><meta charset="utf-8"><title>{title}</title>'
            f'{THEME_TAG}'
            '<style>body{max-width:54rem;margin:2rem auto;padding:0 1rem;font:17px/1.6 system-ui}'
            'a{color:#174b87} input,button{font:inherit} input{width:min(65%,30rem)} ol li{margin-bottom:1rem;overflow-wrap:anywhere}</style>'
            '<link rel="stylesheet" href="/forum/forum-preview.css">'
            f'{NAV}<h1>{title}</h1>{content}')


def read_page(path):
    data = path.read_bytes()
    encoding = 'utf-8' if b'charset=utf-8' in data[:1500].lower() else 'cp1252'
    return DOMAIN.sub('', data.decode(encoding, errors='replace'))


class Archive:
    def __init__(self, directory, *, include_partial=True):
        self.files = {}
        self.routes = {}
        self.titles = {}
        self.listings = {}
        self.pages = {}
        self.aliases = {}
        self.messages = set()
        self.documents = []
        snapshots = ['latest']
        if include_partial:
            snapshots.append('earlier-2006-2015-partial')
        for snapshot in snapshots:
            for host in ('www.questrpg.org', 'questrpg.org'):
                root = directory / snapshot / host / 'forum'
                for path in sorted(root.rglob('*')):
                    if not path.is_file() or not path.resolve().is_relative_to(directory):
                        continue
                    route = '/forum/' + path.relative_to(root).as_posix()
                    if '/.' in route:
                        continue
                    self.files.setdefault(route, path)
                    if 'index.php' in route or route.endswith('index.html'):
                        self.index_page(route, path)

    def index_page(self, route, path):
        html = read_page(path)
        match = ROUTE.fullmatch(route)
        if match and match[1] == 'board':
            self.routes.setdefault(match.groups(), path)
        if 'class="post"' not in html:
            for link in LINK.finditer(html):
                key = ROUTE.fullmatch(link[2])
                label = unescape(re.sub('<[^>]+>', '', link[5])).strip()
                if key and key[1] == 'topic' and label and not label.isnumeric():
                    self.listings.setdefault(key[2], label)
            return
        posts = SUBJECT.findall(html)
        page = PAGE.search(html)
        title = re.search('<title>(.*?)</title>', html, re.I | re.S)
        if not posts or not title:
            return
        topic = posts[0][1]
        if match and match[1] == 'topic' and match[2] == topic and match[3].startswith('msg'):
            self.aliases.setdefault(match.groups(), path)
        self.titles[topic] = unescape(title[1].strip())
        for message, number in posts:
            self.messages.add(message)
            self.routes.setdefault(('topic', number, 'msg' + message), path)
        if page:
            # This forum uses 20 posts per page in both URL formats.
            offset = (int(page[1]) - 1) * 20
            pages = self.pages.setdefault(topic, {})
            if len(posts) > pages.get(offset, 0):
                pages[offset] = len(posts)
                self.routes['topic', topic, str(offset)] = path

    def resolve(self, route):
        if route in ('/', '/forum', '/forum/', '/forum/index.php'):
            route = '/forum/index.html'
        match = ROUTE.fullmatch(route)
        if match:
            return self.routes.get(match.groups()) or self.aliases.get(match.groups())
        return self.files.get(route)

    def page_links(self, topic):
        return ' · '.join(
            f'<a href="/forum/index.php/topic,{topic}.{offset}.html">Page {offset // 20 + 1}</a>'
            for offset in sorted(self.pages.get(topic, {})))

    def catalog(self, query):
        items = []
        for topic in sorted(self.pages, key=lambda t: self.titles[t].casefold()):
            title = self.titles[topic]
            if query.casefold() in f'{topic} {title}'.casefold():
                items.append(f'<li>{escape(title)} · {self.page_links(topic)}</li>')
        results = ''
        if query:
            results = ('<section><h2>Matching posts</h2><p role="status">Searching saved posts…</p>'
                       '<ol id="results"></ol></section><script type="module" src="/forum/search.js"></script>'
                       '<h2>Matching titles and topic numbers</h2>')
        return document('Saved forum topics', search_form(query) + results +
                        f'<p>{len(items)} matching topics</p><ul>{"".join(items)}</ul>')

    def missing(self, route):
        match = ROUTE.fullmatch(route)
        detail = ''
        if match and match[1] == 'topic':
            topic = match[2]
            title = self.titles.get(topic) or self.listings.get(topic, 'Topic ' + topic)
            detail = f'<h2>{escape(title)}</h2>'
            if topic in self.pages:
                detail += '<p>Saved pages from this discussion</p>' + self.page_links(topic)
            else:
                detail += '<p>No posts from this discussion were found in the local archive.</p>'
        return document('Page missing from archive', detail + '<p><a href="/forum/topics">Find a saved discussion</a></p>')

    def annotate(self, link):
        if self.resolve(link[2]):
            return link[0]
        match = ROUTE.fullmatch(link[2])
        if match[1] == 'topic' and match[2] in self.pages:
            return link[0] + ' <small>[missing · saved ' + self.page_links(match[2]) + ']</small>'
        return link[0] + ' <small style="color:#864000;background:white">[missing]</small>'


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body, content_type, status, location = forum_response(
            self.server.archive, self.server.assets, self.path)
        if location:
            self.send_response(status)
            self.send_header('Location', location)
            self.end_headers()
            return
        self.reply(body, content_type, status)

    def reply(self, body, content_type, status):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        scripts = ("'self' 'wasm-unsafe-eval' " if urlsplit(self.path).path in ('/topics', '/forum/topics') else '') + f"'sha256-{THEME_HASH}'"
        self.send_header('Content-Security-Policy',
                         "default-src 'self'; style-src 'self' 'unsafe-inline'; "
                         f"script-src {scripts}; form-action 'self'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(body)


def forum_response(archive, assets, raw_path):
    request = urlsplit(raw_path)
    route = unquote(request.path)
    if route in ('/forum-preview.css', '/forum/forum-preview.css'):
        return (Path(__file__).with_name('forum_preview.css').read_bytes(), 'text/css', 200, None)
    if route in assets:
        return (*assets[route], 200, None)
    if route == '/forum/index.php' and 'action=search' in request.query:
        return (b'', 'text/plain', 302, '/forum/topics')
    if route in ('/literal', '/forum/literal'):
        query = parse_qs(request.query).get('q', [''])[0].strip().casefold()
        matches = []
        for post in archive.documents:
            if query and query in post['body'].casefold():
                matches.append(post)
                if len(matches) == 50:
                    break
        return (json.dumps(matches).encode(), 'application/json', 200, None)
    if route in ('/topics', '/forum/topics'):
        return (archive.catalog(parse_qs(request.query).get('q', [''])[0].strip()).encode(), 'text/html; charset=utf-8', 200, None)
    if route == '/forum/index.php' and request.query:
        route += '?' + unquote(request.query)
    path = archive.resolve(route)
    if not path:
        return (archive.missing(route).encode(), 'text/html; charset=utf-8', 404, None)
    if 'index.php' in path.parts or path.name.startswith('index.php?') or path.suffix == '.html':
        page = LINK.sub(archive.annotate, read_page(path))
        def missing_image(match):
            image = IMAGE.search(match[0])
            if not image:
                return match[0]
            url = urlsplit(image[1])
            return match[0] if url.path and archive.resolve(unquote(url.path)) else ''

        page = IMAGE_LINK.sub(missing_image, page)
        page = IMAGE.sub(missing_image, page)
        page = re.sub(r'</head>', THEME_TAG + '<link rel="stylesheet" href="/forum/forum-preview.css"></head>',
                      page, count=1, flags=re.I)
        page = SEARCH_FORM.sub('<archive-search></archive-search>', page)
        page = re.sub(r'<(input|button|select|textarea)\b', r'<\1 disabled', page, flags=re.I)
        page = page.replace('<archive-search></archive-search>', search_form())
        page = SEARCH_LINK.sub('href="/forum/topics"', page)
        nav = NAV
        match = ROUTE.fullmatch(route)
        if match and match.groups() in archive.aliases and match.groups() not in archive.routes:
            nav += '<p>The saved page for this topic does not contain the requested message.</p>'
        page = re.sub(r'<body\b[^>]*>', lambda m: m[0] + nav, page, count=1, flags=re.I)
        return (page.encode(), 'text/html; charset=utf-8', 200, None)
    return (path.read_bytes(), mimetypes.guess_type(path.name)[0] or 'application/octet-stream', 200, None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path, help='wayback-downloads directory')
    parser.add_argument('--apply', action='store_true', help='Start the local preview on port 8080')
    args = parser.parse_args()
    directory = args.directory.resolve()
    if not (directory / 'latest/www.questrpg.org/forum/index.html').is_file():
        parser.error('Expected latest/www.questrpg.org/forum/index.html in the archive')
    archive = Archive(directory)
    print(f'{len(archive.pages)} topics, {len(archive.messages)} distinct post IDs', flush=True)
    if args.apply:
        try:
            assets = build_search(archive)
        except (OSError, subprocess.CalledProcessError) as error:
            parser.error(f'Cannot build forum search. Check docfind on PATH and script files. {error}')
        with ThreadingHTTPServer(('127.0.0.1', 8080), Handler) as server:
            server.archive = archive
            server.assets = assets
            print('Serving http://127.0.0.1:8080/topics', flush=True)
            server.serve_forever()


if __name__ == '__main__':
    main()
