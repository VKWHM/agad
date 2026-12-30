"""Check that an exact quote appears on a page. Read-only; proves presence, not meaning."""
import argparse
from datetime import date
import hashlib
from html.parser import HTMLParser
import re
import sys
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

LIMIT = 10_000_000


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        self.skip += tag in ('script', 'style')

    def handle_endtag(self, tag):
        if tag in ('script', 'style') and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


class HttpsOnly(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urlsplit(newurl).scheme != 'https':
            raise ValueError('Refusing a redirect away from https')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def normalize(text):
    # Markup splits words and changes spacing or quote marks, so ignore only those.
    text = text.translate(str.maketrans({'‘': "'", '’': "'", '“': '"', '”': '"', '`': None, '\u200b': None}))
    return re.sub(r'\s+', '', text)


def read(url):
    if urlsplit(url).scheme != 'https':
        raise ValueError('Use an https URL')
    request = Request(url, headers={'User-Agent': 'Mozilla/5.0 (compatible; quote-check)'})
    with build_opener(HttpsOnly).open(request, timeout=30) as response:
        body = response.read(LIMIT + 1)
        if len(body) > LIMIT:
            raise ValueError('Page is too large to check')
        kind = response.headers.get_content_type()
        if not (kind.startswith('text/') or kind in ('application/json', 'application/xhtml+xml')):
            raise ValueError(f'Cannot check {kind}')
        return response.url, body, body.decode(response.headers.get_content_charset() or 'utf-8', 'replace'), kind


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('quote')
    args = parser.parse_args()
    try:
        if len(args.quote.split()) < 4:
            raise ValueError('Quote at least four consecutive words')
        final, body, text, kind = read(args.url)
        if 'html' in kind:
            page = Text()
            page.feed(text)
            text = ''.join(page.parts)
    except (OSError, ValueError, LookupError) as error:
        print(f'NOT CHECKED: {error}', file=sys.stderr)
        return 2
    found = normalize(args.quote) in normalize(text)
    print(f"{'FOUND' if found else 'NOT FOUND'} {final} read={date.today()} sha256={hashlib.sha256(body).hexdigest()[:16]}")
    if not found:
        print('The page may be rendered by script or worded differently. Do not cite this quote as primary.')
    return 0 if found else 1


if __name__ == '__main__':
    sys.exit(main())
