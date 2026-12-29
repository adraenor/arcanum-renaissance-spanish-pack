#!/usr/bin/env python3
"""Build a reproducible language pack from the checked-in text resources."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import unicodedata
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

FORMAT = re.compile(r"%[-+ #0'123456789.*$hljztL]*[diuoxXfFeEgGaAcspn%]")
TOKEN = re.compile(r"@[sktpid]\d+@")
SUBTITLES = re.compile(r'module/(?:movies/[a-z0-9_]+|sound/speech/slide/v[0-9]+_[mf])(?:\.[0-9])?\.srt')
LOCALE = re.compile(r"[a-z]{2,3}(?:-[a-z]{2,8})*")


def check_catalogue(raw):
    keys = set()
    if len(raw) > 1024 * 1024 or raw.startswith(b'\xef\xbb\xbf'):
        raise ValueError('Use UTF-8 without a BOM, up to 1 MiB')
    for n, line in enumerate(raw.decode('utf-8').split('\n'), 1):
        line = line.removesuffix('\r')
        if not line or line.startswith('#'):
            continue
        key, value = line.split('\t')
        if (not key or not value or key in keys or key.count('%') != value.count('%')
                or FORMAT.findall(key) != FORMAT.findall(value)
                or TOKEN.findall(key) != TOKEN.findall(value)
                or any(f.endswith('n') for f in FORMAT.findall(value))):
            raise ValueError(f'Invalid or repeated translation on line {n}')
        keys.add(key)
    if not 0 < len(keys) <= 4096:
        raise ValueError('Expected 1 to 4096 entries')
    return len(keys)


def build(root, destination):
    meta = json.loads((root / 'pack.json').read_text(encoding='utf-8'))
    locale = meta['locale']
    if meta['format'] != 1 or not LOCALE.fullmatch(locale) or len(locale) > 15:
        raise ValueError('Unsupported pack format or locale')
    for key in ('version', 'minimum', 'maximum'):
        if not re.fullmatch(r'(?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){2}', meta[key]):
            raise ValueError(key)
    files = {}
    seen = set()
    for path in sorted(root.rglob('*'), key=lambda p: p.as_posix()):
        name = path.relative_to(root).as_posix()
        if path.is_symlink():
            raise ValueError(name)
        if path.is_dir() or name == 'pack.json':
            continue
        subtitles = SUBTITLES.fullmatch(name)
        if name.lower() in seen or '..' in name or not subtitles and not re.fullmatch(
                r"interface\.tsv|(?:global|module)/(?:[a-z0-9_][a-z0-9 _'.-]*/)+[a-z0-9_][a-z0-9 _'.-]*\.(?:mes|dlg)|notices/[a-zA-Z0-9_-]+\.(?:txt|rtf)", name):
            raise ValueError(name)
        seen.add(name.lower())
        data = path.read_bytes()
        if not data or len(data) > 8 * 1024 * 1024 or (not name.startswith('notices/') and b'\0' in data):
            raise ValueError(name)
        if name == 'interface.tsv':
            print(check_catalogue(data), 'translated interface strings')
        elif subtitles:
            if meta.get('modules') != ['Arcanum']:
                raise ValueError(name)
            # SubRip files are UTF-8 NFC whatever the resource encoding.
            for number, line in enumerate(data.decode('utf-8').splitlines(), 1):
                if unicodedata.normalize('NFC', line) != line:
                    raise ValueError(f'{name}: line {number} is not NFC')
        elif meta['encoding'] == 'utf-8' and not name.startswith('notices/'):
            data.decode('utf-8')
        files[name] = data
    if not any(not n.startswith('notices/') for n in files):
        raise ValueError('Missing translations')
    meta['files'] = {k: hashlib.sha256(v).hexdigest() for k, v in files.items()}
    files['pack.json'] = json.dumps(meta, ensure_ascii=False, sort_keys=True, indent=2).encode() + b'\n'
    destination.mkdir(parents=True, exist_ok=True)
    asset = destination / f"arcanum-{locale}-{meta['version']}.zip"
    with ZipFile(asset, 'w') as archive:
        for name, data in sorted(files.items()):
            info = ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    digest = hashlib.sha256(asset.read_bytes()).hexdigest()
    (destination / 'SHA256SUMS.txt').write_bytes(f'{digest}  {asset.name}\n'.encode())
    print(asset, len(files), digest)
    return asset


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', nargs='?', type=Path, default=Path('pack'))
    parser.add_argument('--output', type=Path, default=Path('dist'))
    args = parser.parse_args()
    build(args.source, args.output)
