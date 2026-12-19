#!/usr/bin/env python3
"""Build saved forum pages for a static web package; preview unless --apply."""

from __future__ import annotations

import argparse
from html import escape
from pathlib import Path
import re

from serve_forum import Archive, build_search, document, forum_response, search_form


QUERY_LINK = re.compile(r'(?:/forum/)?index\.php\?(topic|board)=(\d+)\.(msg\d+|\d+)(?:\.0)?', re.I)


def static_html(body: bytes) -> bytes:
    text = body.decode('utf-8')
    text = QUERY_LINK.sub(lambda match: f'/forum/index.php/{match[1]},{match[2]}.{match[3]}.html', text)
    return text.replace('"/forum/topics"', '"/forum/topics/"').encode('utf-8')


def forum_files(directory: Path) -> dict[str, bytes]:
    directory = directory.resolve()
    if not (directory / 'latest/www.questrpg.org/forum/index.html').is_file():
        raise ValueError('forum directory must contain latest/www.questrpg.org/forum/index.html')
    archive = Archive(directory)
    assets = build_search(archive)
    files = {route.lstrip('/'): data for route, (data, _) in assets.items()}
    files['forum/forum-preview.css'] = Path(__file__).with_name('forum_preview.css').read_bytes()

    home, _, status, _ = forum_response(archive, assets, '/forum/')
    if status != 200:
        raise ValueError('forum homepage is missing')
    files['forum/index.html'] = static_html(home)

    topics = ''.join(
        f'<li>{escape(archive.titles[topic])} · {archive.page_links(topic)}</li>'
        for topic in sorted(archive.pages, key=lambda item: archive.titles[item].casefold()))
    catalog = document('Saved forum topics', search_form() +
                       '<section><h2>Matching posts</h2><p role="status"></p><ol id="results"></ol></section>'
                       '<script type="module" src="/forum/search.js"></script>'
                       '<h2>Saved topics</h2>' + f'<ul>{topics}</ul>')
    files['forum/topics/index.html'] = static_html(catalog.encode())

    for key in set(archive.routes) | set(archive.aliases):
        kind, number, target = key
        route = f'/forum/index.php/{kind},{number}.{target}.html'
        body, _, status, _ = forum_response(archive, assets, route)
        if status == 200:
            files[route.lstrip('/')] = static_html(body)

    for route, source in archive.files.items():
        if '?' in route or route.endswith('.html') or 'index.php' in route:
            continue
        if route.lstrip('/') not in files:
            files[route.lstrip('/')] = source.read_bytes()
    return files


def write_forum(files: dict[str, bytes], output: Path) -> None:
    output = output.resolve()
    if not output.is_dir() or not (output / 'index.html').is_file():
        raise ValueError('output must be an existing web package with index.html')
    if (output / 'forum').exists():
        raise ValueError('output already has a forum directory; existing files are never overwritten')
    for name, data in files.items():
        destination = output / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open('xb') as stream:
            stream.write(data)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--forum-dir', type=Path, required=True, help='local wayback-downloads directory')
    parser.add_argument('--output-dir', type=Path, required=True, help='existing static web package')
    parser.add_argument('--apply', action='store_true', help='write forum files; default is preview')
    args = parser.parse_args()
    try:
        files = forum_files(args.forum_dir)
        output = args.output_dir.resolve()
        if not output.is_dir() or not (output / 'index.html').is_file() or (output / 'forum').exists():
            raise ValueError('output must be a web package without a forum directory')
        print(f'{len(files)} forum files, {sum(map(len, files.values()))} bytes -> {output / "forum"}')
        if args.apply:
            write_forum(files, output)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
