"""Beginner Android QA evidence collector. Standard library only."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import html
import json
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent
PATTERN = re.compile(r"^\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\.\d+\s+\d+\s+\d+\s+([VDIWEF])\s+([^:]+):\s?(.*)$")

def analyze(text):
    levels = Counter()
    events = []
    matched = 0
    for line in text.splitlines():
        m = PATTERN.match(line)
        if not m:
            continue
        matched += 1
        level, tag, message = m.groups()
        levels[level] += 1
        if level in ('E', 'F') or 'FATAL EXCEPTION' in message or 'ANR in ' in message:
            events.append({'level': level, 'tag': tag.strip(), 'message': message})
    return {'parsed_lines': matched, 'unparsed_lines': len(text.splitlines())-matched,
            'levels': dict(levels), 'diagnostic_candidates': events}

def write_report(text, destination, source, metadata=None):
    destination.mkdir(parents=True, exist_ok=True)
    result = {'source': source, 'created_utc': datetime.now(timezone.utc).isoformat(),
              'metadata': metadata or {}, **analyze(text)}
    (destination/'summary.json').write_text(json.dumps(result, indent=2))
    rows = ''.join('<tr><td>'+html.escape(e['level'])+'</td><td>'+html.escape(e['tag'])+'</td><td>'+html.escape(e['message'])+'</td></tr>' for e in result['diagnostic_candidates'])
    body = f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>Android QA lab report</title>
    <style>body{{font:16px system-ui;max-width:950px;margin:40px auto;padding:20px}}td,th{{border:1px solid #ccc;padding:8px;text-align:left}}table{{border-collapse:collapse;width:100%}}td{{overflow-wrap:anywhere}}</style>
    <h1>Android QA lab report</h1><p>Source: {html.escape(source)}</p>
    <p>Parsed lines: {result['parsed_lines']}. Unparsed lines: {result['unparsed_lines']}.</p>
    <p>Levels: {html.escape(json.dumps(result['levels']))}</p>
    <p>Diagnostic candidates require manual triage; these are not confirmed defects or carrier KPIs.</p>
    <table><tr><th>Level</th><th>Tag</th><th>Message</th></tr>{rows}</table></html>"""
    (destination/'report.html').write_text(body)
    return result

def collect(serial, destination):
    if not shutil.which('adb'):
        raise ValueError('ADB is missing. Install official Android SDK Platform-Tools and add adb to PATH.')
    def run(args):
        proc = subprocess.run(['adb','-s',serial,*args], capture_output=True, text=True, timeout=60)
        if proc.returncode:
            raise ValueError(proc.stderr.strip() or 'ADB command failed')
        return proc.stdout
    if run(['get-state']).strip() != 'device':
        raise ValueError('Device is unavailable. Check USB debugging and authorize this computer on the phone.')
    metadata = {key: run(['shell','getprop',prop]).strip() for key, prop in
                [('model','ro.product.model'),('android_version','ro.build.version.release')]}
    text = run(['logcat','-d','-v','threadtime','-t','2000'])
    destination.mkdir(parents=True, exist_ok=True)
    (destination/'logcat.txt').write_text(text)
    return write_report(text, destination, 'LIVE ADB capture; device logs require review before sharing', metadata)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='mode', required=True)
    demo = sub.add_parser('demo', help='Analyze synthetic logs; no device required')
    demo.add_argument('--out', type=Path, default=Path('runs/demo'))
    capture = sub.add_parser('collect', help='Read logs from your authorized Android device')
    capture.add_argument('--serial', required=True)
    capture.add_argument('--out', type=Path, default=Path('runs/device'))
    args = parser.parse_args()
    try:
        if args.mode == 'demo':
            result = write_report((ROOT/'samples/synthetic_logcat.txt').read_text(), args.out,
                                  'SYNTHETIC DEMO - not a real device or carrier test')
        else:
            result = collect(args.serial, args.out)
    except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f'Error: {exc}\n')
    print(f"Report: {args.out/'report.html'}; diagnostic candidates: {len(result['diagnostic_candidates'])}")

if __name__ == '__main__':
    main()
