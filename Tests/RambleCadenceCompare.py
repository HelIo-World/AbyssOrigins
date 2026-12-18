"""Reproduce the pre-fix control in isolation and compare matched schedules."""
from pathlib import Path
import csv
import hashlib
import io
import json
import re
import tempfile
from contextlib import redirect_stdout

import RambleCadence as cadence
from RambleCadenceBuild import PROOF, SRC, build, sha

FINAL=PROOF/'RambleCadence'
CONTROL=PROOF/'RambleCadenceBefore'
PATCH=CONTROL/'cadence.patch'
FILES=['RambleMotion.cs','RambleGreeting.cs']


def restore(folder,control):
    # Apply the recorded hunks in reverse to temporary copies only. Never
    # compile or change an arbitrary path from a patch. Both restored files
    # must match the hashes recorded before the fixes.
    parts=PATCH.read_text(encoding='utf8').split('--- a/')[1:]
    if len(parts)!=len(FILES):raise ValueError('Unexpected number of source files')
    for name,entry in zip(FILES,parts):
        if not entry.startswith('Assets/Moss/'+name+'\n'):raise ValueError('Unexpected source name')
        lines=(SRC/name).read_text(encoding='utf8').splitlines(keepends=True)
        hunks=re.split(r'(?m)^@@ -(\d+),(\d+) \+(\d+),(\d+) @@.*\n',entry)
        for i in reversed(range(1,len(hunks),5)):
            _,m,start,n=map(int,hunks[i:i+4])
            h=hunks[i+4].splitlines(keepends=True)
            before=[t[1:] for t in h if t[0] in ' -']
            after=[t[1:] for t in h if t[0] in ' +']
            if len(before)!=m or len(after)!=n or lines[start-1:start+n-1]!=after:
                raise ValueError('Runtime changed since this experiment. Keep the original comparison.')
            lines[start-1:start+n-1]=before
        text=''.join(lines)
        expected=control['inputs_sha256'][name]
        for candidate in (text,text.replace('\n','\r\n'),text.rstrip('\n')+'\r\n'):
            data=candidate.encode('utf8')
            if hashlib.sha256(data).hexdigest()==expected:
                (folder/name).write_bytes(data)
                break
        else:raise ValueError('Control hash mismatch for '+name)


def main():
    control=json.loads((CONTROL/'summary.json').read_text(encoding='utf8'))
    final=json.loads((FINAL/'summary.json').read_text(encoding='utf8'))
    cadence.validate(final)
    for d,s in [(FINAL,final),(CONTROL,control)]:
        if any(sha(d/f)!=h for f,h in s['sha256'].items()):raise ValueError('Capture mismatch '+str(d))
    with tempfile.TemporaryDirectory(dir=FINAL) as tmp:
        folder=Path(tmp)
        restore(folder,control)
        driver=build(folder,motion=folder/FILES[0],greeting=folder/FILES[1])
        driver[2]['RambleCadence.py']=sha(Path(cadence.__file__))
        matched=driver[2].copy()
        for file in FILES:matched[file]=sha(SRC/file)
        if matched!=final['inputs_sha256']:raise ValueError('Refresh final capture before comparison')
        with redirect_stdout(io.StringIO()):
            replay=cadence.record(folder,driver,folder)
        if replay['sha256']!=control['sha256']:
            raise ValueError('Control replay differs from original captures')
        # Compare every input transition time and frame count in both runs.
        def schedule(path):
            with (path/'routes.csv').open(encoding='utf8',newline='') as f:
                return [row[:7] for row in list(csv.reader(f))[1:]]
        if schedule(folder)!=schedule(FINAL):raise ValueError('Unmatched events')
    columns=['brake_mm','cancel_claw_event_mm','cancel_claw_half_sec_mm','ankle_step_mm',
             'claw_step_mm','slip_mm','root_error_mm','min_span_mm','delay_ms']
    with (FINAL/'comparison.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f)
        w.writerow(['mode','revision','frames','within_frame','invisible','heel_mm']+columns)
        for mode in final['profiles']:
            for rev,summary in [('before',replay),('after',final)]:
                p=summary['profiles'][mode]
                w.writerow([mode,rev,p['frames'],p['within_frame'],p['invisible'],p.get('heel_mm',[''])[0]]+
                           [p[key][0] for key in columns])
    report=dict(matched_replays=final['replays'],intervals=final['frames'],changed=FILES,
                pre_fix_inputs=replay['inputs_sha256'],matched_control_outputs=replay['sha256'],
                post_fix_outputs=final['sha256'],comparison_sha256=sha(FINAL/'comparison.csv'),
                script_sha256=sha(Path(__file__)),patch_sha256=sha(PATCH))
    (FINAL/'comparison.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print(final['replays'],'paired schedules; control route, CSV and pose hashes matched.')


if __name__=='__main__':main()
