"""Wait up to 25 seconds for an artifact; this does not limit model execution."""
from pathlib import Path
import time,runpy
root=Path(__file__).resolve().parents[1]
until=time.monotonic()+25
while time.monotonic()<until:
    requests=(root/'execution/decisions').glob('*.request.json')
    if any(not p.with_name(p.name.replace('.request.json','.response.json')).exists() for p in requests):break
    if (root/'execution/batch-summary.json').exists():break
    time.sleep(1)
runpy.run_path(str(root/'analysis/compact_review.py'),run_name='__main__')
