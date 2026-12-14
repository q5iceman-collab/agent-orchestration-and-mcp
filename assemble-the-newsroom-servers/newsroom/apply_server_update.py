"""Update the capstone server map while preserving the student topic and role settings."""
import json
from pathlib import Path
r=Path(__file__).resolve().parent
p=r/'config.json';c=json.loads(p.read_text(encoding='utf-8'))
if c.get('project')!='AI Research Newsroom' or c.get('sdk',{}).get('version')!='2.3.0':
    raise RuntimeError('Apply this update only to the v2 newsroom starter from the foundation lesson')
patch=json.loads((r/'servers-update.json').read_text())
c['servers'].update(patch['servers']);c['stage']='servers'
c['checkpoints'][1]['status']='ready to inspect'
p.write_text(json.dumps(c,indent=2),encoding='utf-8')
print('Server map updated. Topic, role settings and budgets preserved.')
