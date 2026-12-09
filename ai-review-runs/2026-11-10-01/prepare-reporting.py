"""Prepare read-only aggregation tools in the new run, never touch historical scripts."""
from pathlib import Path
ROOT=Path(__file__).resolve().parent;OLD=ROOT.parent/'2026-11-03-01'
for name in ['collect-results.py','diagnose-displays.mjs','narrative-triage.py','audit-progress.mjs']:
 p=ROOT/name
 assert not p.exists(),name+' already prepared'
 text=(OLD/name).read_text(encoding='utf-8-sig').replace('v06_builder','v07_builder').replace('protocol-v06','protocol-v07').replace("'0.6'","'0.7'").replace("'0.3'","'0.4'")
 if name=='diagnose-displays.mjs':text=text.replace('contract_display_rule:protocol.quality_metric.display_rule','contract_display_templates:protocol.quality_metric.display_templates')
 p.write_text(text,encoding='utf-8')
print('Prepared four aggregation helpers; no experimental outputs created.')
