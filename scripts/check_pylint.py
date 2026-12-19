"""Reject findings beyond the reviewed legacy Pylint baseline."""
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / '.github/lint/baseline.json'


def fingerprints(messages):
    """Count findings by location and content, independent of line movement."""
    result = Counter()
    for item in messages:
        message = item['message']
        if item['symbol'] == 'duplicate-code':
            # Pylint chooses either source excerpt; identify pairs and block sizes instead.
            blocks = re.findall(r'^==(.+):\[(\d+):(\d+)\]', message, re.MULTILINE)
            message = str(sorted((name, int(end) - int(start)) for name, start, end in blocks))
        result[item['path'], item['symbol'], item['obj'], message] += 1
    return result


def main():
    """Run all checks; fail on tool errors or new occurrences of any finding."""
    files = subprocess.check_output(
        ['git', 'ls-files', '-z', '*.py'], cwd=ROOT).decode().split('\0')[:-1]
    result = subprocess.run(
        [sys.executable, '-m', 'pylint', '--output-format=json', '--reports=n',
         '--score=n', *files], cwd=ROOT, capture_output=True, text=True, check=False)
    if result.returncode < 0 or result.returncode & (1 | 32):
        print(result.stdout + result.stderr, file=sys.stderr)
        return 1
    messages = json.loads(result.stdout)
    baseline = json.loads(BASELINE.read_text(encoding='utf-8'))
    new = fingerprints(messages) - fingerprints(baseline)
    for (path, symbol, obj, message), count in sorted(new.items()):
        print(f'{path}: {obj}: {symbol}: {message} ({count} new)')
    print(f'Pylint: {len(messages)} findings; {sum(new.values())} new.')
    return int(bool(new))


if __name__ == '__main__':
    sys.exit(main())
