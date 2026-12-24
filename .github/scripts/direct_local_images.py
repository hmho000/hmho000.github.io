"""Use the site's original URLs for images wrapped by GitHub's Markdown renderer."""
from html.parser import HTMLParser
from pathlib import Path
import sys
from urllib.parse import urlsplit


class LocalImages(HTMLParser):
    def __init__(self, site_url):
        super().__init__()
        self.site = urlsplit(site_url)
        self.replacements = {}

    def handle_starttag(self, tag, attrs):
        if tag != 'img':
            return
        attrs = dict(attrs)
        source = attrs.get('src', '')
        canonical = attrs.get('data-canonical-src', '')
        original = urlsplit(canonical)
        if (urlsplit(source).hostname == 'camo.githubusercontent.com'
                and original.scheme == 'https'
                and original.netloc == self.site.netloc
                and original.path.startswith('/images/')):
            self.replacements[source] = canonical


def restore(directory, site_url):
    count = 0
    for path in Path(directory).rglob('*.html'):
        content = path.read_bytes().decode('utf-8')
        parser = LocalImages(site_url)
        parser.feed(content)
        if parser.replacements:
            for source, canonical in parser.replacements.items():
                content = content.replace(source, canonical)
            path.write_bytes(content.encode('utf-8'))
            count += len(parser.replacements)
    print(f'Restored {count} local image URLs.')


if __name__ == '__main__':
    restore(sys.argv[1], sys.argv[2])
