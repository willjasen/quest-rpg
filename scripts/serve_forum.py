"""Index the saved Quest forum. Pass --apply to serve on loopback."""
import argparse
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
NAV = '<nav style="padding:12px;background:#fff;color:#222;font:16px sans-serif"><a href="/">Forum home</a> · <a href="/topics">Browse saved topics</a></nav>'


def document(title, content):
    return (f'<!doctype html><meta charset="utf-8"><title>{title}</title>'
            '<style>body{max-width:54rem;margin:2rem auto;padding:0 1rem;font:17px/1.6 system-ui}'
            'a{color:#174b87} input,button{font:inherit}</style>'
            f'{NAV}<h1>{title}</h1>{content}')


def read_page(path):
    data = path.read_bytes()
    encoding = 'utf-8' if b'charset=utf-8' in data[:1500].lower() else 'cp1252'
    return DOMAIN.sub('', data.decode(encoding, errors='replace'))


class Archive:
    def __init__(self, directory):
        self.files = {}
        self.routes = {}
        self.titles = {}
        self.listings = {}
        self.pages = {}
        self.aliases = {}
        self.messages = set()
        for snapshot in ('latest', 'earlier-2006-2015-partial'):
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
        return document('Saved forum topics',
                        f'<form><input name="q" aria-label="Title or topic number" '
                        f'placeholder="Title or topic number" value="{escape(query)}"> '
                        f'<button>Search</button></form><p>{len(items)} matching topics</p>'
                        f'<ul>{"".join(items)}</ul>')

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
        return document('Page missing from archive', detail + '<p><a href="/topics">Find a saved discussion</a></p>')

    def annotate(self, link):
        if self.resolve(link[2]):
            return link[0]
        match = ROUTE.fullmatch(link[2])
        if match[1] == 'topic' and match[2] in self.pages:
            return link[0] + ' <small>[missing · saved ' + self.page_links(match[2]) + ']</small>'
        return link[0] + ' <small style="color:#864000;background:white">[missing]</small>'


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        request = urlsplit(self.path)
        route = unquote(request.path)
        archive = self.server.archive
        if route == '/topics':
            return self.html(archive.catalog(parse_qs(request.query).get('q', [''])[0]))
        if route == '/forum/index.php' and request.query:
            route += '?' + unquote(request.query)
        path = archive.resolve(route)
        if not path:
            return self.html(archive.missing(route), 404)
        if 'index.php' in path.parts or path.name.startswith('index.php?') or path.suffix == '.html':
            page = LINK.sub(archive.annotate, read_page(path))
            nav = NAV
            match = ROUTE.fullmatch(route)
            if match and match.groups() in archive.aliases and match.groups() not in archive.routes:
                nav += '<p>The saved page for this topic does not contain the requested message.</p>'
            page = re.sub(r'<body\b[^>]*>', lambda m: m[0] + nav, page, count=1, flags=re.I)
            return self.html(page)
        self.reply(path.read_bytes(), mimetypes.guess_type(path.name)[0] or 'application/octet-stream', 200)

    def html(self, page, status=200):
        self.reply(page.encode(), 'text/html; charset=utf-8', status)

    def reply(self, body, content_type, status):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        forms = "'self'" if urlsplit(self.path).path == '/topics' else "'none'"
        self.send_header('Content-Security-Policy',
                         "default-src 'self'; style-src 'self' 'unsafe-inline'; "
                         f"script-src 'none'; form-action {forms}; base-uri 'none'")
        self.end_headers()
        self.wfile.write(body)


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
        with ThreadingHTTPServer(('127.0.0.1', 8080), Handler) as server:
            server.archive = archive
            print('Serving http://127.0.0.1:8080/topics', flush=True)
            server.serve_forever()


if __name__ == '__main__':
    main()
