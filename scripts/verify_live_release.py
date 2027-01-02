"""Compare a published static release to its built files without sending drafts."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import time
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--origin', default='https://usel-toski-po-miru.art')
    parser.add_argument('--dist', type=Path, default=Path('dist'))
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    origin = args.origin.rstrip('/')
    sitemap = ET.parse(args.dist / 'sitemap.xml')
    urls = [node.text for node in sitemap.findall('.//{*}loc')]
    assert urls and len(urls) == len(set(urls))
    assert all(url.startswith(origin + '/') and not urlsplit(url).query
               and not urlsplit(url).fragment for url in urls)
    paths = [url[len(origin):] + 'index.html' for url in urls]
    paths.extend('/' + str(file.relative_to(args.dist)).replace('\\', '/')
                 for file in args.dist.rglob('*.html') if file.name != 'index.html')
    paths += ['/robots.txt', '/sitemap.xml']
    paths.extend('/' + str(file.relative_to(args.dist)).replace('\\', '/')
                 for file in (args.dist / 'assets').glob('*.js'))

    def check(path):
        local = args.dist / path.lstrip('/')
        public = path.removesuffix('index.html') if path.endswith('/index.html') else path
        url = origin + public
        expected = sha256(local.read_bytes()).hexdigest()
        result = {'url': url, 'expected_sha256': expected}
        for attempt in range(3):
            try:
                request = Request(url, headers={'User-Agent': 'Uzel-release-check/1.0'})
                with urlopen(request, timeout=35) as response:
                    digest = sha256(response.read()).hexdigest()
                    result.update(status=response.status, url_after_redirects=response.url,
                                  actual_sha256=digest, attempts=attempt + 1)
                    if digest != expected:
                        raise ValueError('Published bytes differ from built release')
                    if response.url != url or response.status != 200:
                        raise ValueError('Expected HTTP 200 without redirect')
                    result.pop('error', None)
                    return result
            except Exception as exc:
                result['error'] = str(exc)
                if attempt < 2:
                    time.sleep(1 + attempt)
        return result

    results = []
    with ThreadPoolExecutor(max_workers=5) as pool:
        for result in pool.map(check, paths):
            results.append(result)
            if len(results) % 100 == 0:
                print(f'{len(results)} files checked', flush=True)
    failures = [result for result in results if 'error' in result]
    report = {
        'origin': origin, 'checked_at_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        'canonical_pages': len(urls), 'checked_files': len(results),
        'failures': failures, 'results': results,
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({key: value for key, value in report.items() if key != 'results'}, ensure_ascii=False))
    return bool(failures)


if __name__ == '__main__':
    raise SystemExit(main())
