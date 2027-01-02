#!/usr/bin/env python3
"""Check emitted links without treating blocked or rate-limited hosts as successes.

HTTP checks request only headers for recording providers and music links. Other
links receive a range GET. No page content or recordings are saved.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import time
from urllib.parse import unquote, urldefrag, urljoin, urlsplit, quote


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids = [], set()
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get('id'):
            self.ids.add(attrs['id'])
        for name in ('href', 'src', 'poster', 'action'):
            if attrs.get(name):
                self.links.append(attrs[name])


def route_of(file, root):
    relative = file.relative_to(root).as_posix()
    return '/' + relative.removesuffix('index.html') if relative.endswith('index.html') else '/' + relative


def census(root, origin):
    pages = {}
    for file in sorted(root.rglob('*.html')):
        parsed = Links()
        parsed.feed(file.read_text(encoding='utf-8'))
        pages[route_of(file, root)] = parsed
    external, errors, internal_count = defaultdict(set), [], 0
    for route, page in pages.items():
        for target in page.links:
            url = urljoin(origin + route, target)
            parts = urlsplit(url)
            if parts.scheme not in ('http', 'https'):
                continue
            if parts.netloc != urlsplit(origin).netloc:
                external[urldefrag(url)[0]].add(route)
                continue
            internal_count += 1
            path = unquote(parts.path)
            if path in pages:
                fragment = unquote(parts.fragment)
                # The catalogue stores its filter in the URL fragment.
                app_fragment = path.endswith('/katalog/') and fragment.startswith('q=')
                if fragment and not app_fragment and fragment not in pages[path].ids:
                    errors.append({'page': route, 'url': url, 'error': 'missing fragment'})
            elif not (root / path.lstrip('/')).is_file():
                errors.append({'page': route, 'url': url, 'error': 'missing target'})
    return pages, external, internal_count, errors


def head_only(url, pages):
    host, path = urlsplit(url).hostname or '', urlsplit(url).path.lower()
    return (any(p.startswith('/muzyka/') for p in pages) or
            bool(re.search(r'\.(?:mp3|m4a|ogg|wav|flac|aac|mp4|webm)(?:$|\?)', path)) or
            any(part in host for part in ('youtube.', 'youtu.be', 'rutube.', 'soundcloud.', 'audiostories.', 'music.', 'vk.com')) or
            '/live/movies/' in path or '/audio/' in path)


def request(url, method, timeout, user_agent):
    encoded = quote(url, safe=":/?&=%;+!@$,()*'[]~")
    command = ['curl', '--globoff', '--silent', '--location', '--proto', '=http,https',
               '--connect-timeout', '5', '--max-time', str(timeout), '--max-redirs', '8',
               '--output', '/dev/null', '--write-out', '%{http_code}\t%{url_effective}',
               '--user-agent', user_agent]
    command += ['--head'] if method == 'HEAD' else ['--range', '0-4095', '--max-filesize', '262144']
    result = subprocess.run(command + [encoded], capture_output=True, text=True)
    code, _, final = result.stdout.partition('\t')
    numeric = int(code) if code.isdigit() and code != '000' else None
    # curl 63 means the reachable resource exceeds our download limit.
    if result.returncode not in (0, 63):
        return {'method': method, 'status': numeric, 'error': 'curl-' + str(result.returncode), 'final_url': final, 'user_agent': user_agent}
    return {'method': method, 'status': numeric, 'final_url': final, 'user_agent': user_agent}


def audit_host(rows, timeout, pause, user_agent):
    records = []
    for url, pages in rows:
        method = 'HEAD' if head_only(url, pages) else 'GET'
        attempts = [request(url, method, timeout, user_agent)]
        first = attempts[-1]
        if first.get('status') in (404, 405, 410, 500, 502, 503, 504) or first.get('error'):
            time.sleep(pause)
            attempts.append(request(url, method, timeout, user_agent))
        latest = attempts[-1]
        status = latest.get('status')
        category = 'working' if status and 200 <= status < 300 and not latest.get('error') else (
            'broken' if status in (404, 410) and len(attempts) > 1 and attempts[0].get('status') == status else 'unverified')
        record = {'url': url, 'pages': sorted(pages), 'result': category, 'method': method, 'attempts': attempts}
        records.append(record)
        print(json.dumps({'result': category, 'status': status, 'url': url}, ensure_ascii=False), flush=True)
        time.sleep(pause)
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path('dist'))
    parser.add_argument('--origin', default='https://usel-toski-po-miru.art')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=10)
    parser.add_argument('--timeout', type=int, default=12)
    parser.add_argument('--pause', type=float, default=.35)
    parser.add_argument('--internal-only', action='store_true')
    parser.add_argument('--user-agent', default='Mozilla/5.0', help='Record and use this User-Agent for each HTTP attempt')
    parser.add_argument('--reuse-report', type=Path, help='Reuse working URL evidence from an earlier report, with its date retained')
    args = parser.parse_args()
    pages, external, count, errors = census(args.root, args.origin.rstrip('/'))
    groups = defaultdict(list)
    records, previous, previous_date = [], {}, None
    if args.reuse_report and not args.internal_only:
        earlier = json.loads(args.reuse_report.read_text(encoding='utf-8'))
        if earlier['origin'].rstrip('/') != args.origin.rstrip('/'):
            raise ValueError('Evidence report has a different origin')
        previous_date = earlier.get('checked_at') or datetime.fromtimestamp(args.reuse_report.stat().st_mtime, timezone.utc).isoformat()
        previous = {record['url']: record for record in earlier['external'] if record['result'] == 'working'}
    for url, refs in external.items():
        if url in previous:
            record = {**previous[url], 'pages': sorted(refs), 'reused_evidence_at': previous[url].get('reused_evidence_at', previous_date)}
            records.append(record)
        else:
            groups[urlsplit(url).hostname].append((url, refs))
    if not args.internal_only:
        with ThreadPoolExecutor(args.workers) as pool:
            results = pool.map(lambda rows: audit_host(rows, args.timeout, args.pause, args.user_agent), sorted(groups.values(), key=len, reverse=True))
            for group in results:
                records.extend(group)
    report = {'checked_at': datetime.now(timezone.utc).isoformat(), 'origin': args.origin, 'html_pages': len(pages), 'internal_links_checked': count,
              'internal_errors': errors, 'external_unique': len(external), 'user_agent': args.user_agent,
              'external_counts': dict(Counter(r['result'] for r in records)),
              'external_reused_working': sum('reused_evidence_at' in r for r in records),
              'external': sorted(records, key=lambda r: (r['result'], r['url']))}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in report.items() if key != 'external'}, ensure_ascii=False), flush=True)
    return bool(errors or any(r['result'] != 'working' for r in records))


if __name__ == '__main__':
    raise SystemExit(main())
