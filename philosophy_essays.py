"""One reviewed file per philosophical essay, in reading order."""
from pathlib import Path
import json

DATA = Path(__file__).with_name('philosophy_data')
ESSAYS = [json.loads(path.read_text(encoding='utf-8'))
          for path in sorted(DATA.glob('[0-9][0-9]-*.json'))]
