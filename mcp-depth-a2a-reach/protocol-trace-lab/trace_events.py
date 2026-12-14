"""Small local event log shared by the lead and specialist processes."""
import json
import time
from pathlib import Path

TRACE = Path(__file__).with_name('trace-events.jsonl')

def record(protocol, event, detail, file):
    item = {'time_ns': time.time_ns(), 'protocol': protocol, 'event': event,
            'detail': detail, 'file': file}
    with TRACE.open('a', encoding='utf-8') as out:
        out.write(json.dumps(item) + '\n')
