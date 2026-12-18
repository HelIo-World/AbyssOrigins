"""Fast consistency gate for fourth-layer forest measurements.
Run the described geometry and route checks again after changing assets."""
from pathlib import Path
import json,hashlib
base=Path(__file__).resolve().parents[2]
src=base/'Art'/'LayersFlora'
out=base/'Proof'/'LayersFlora'
def get(name,path=out):return json.loads((path/(name+'.json')).read_text(encoding='utf8'))
def sha(name):return hashlib.sha256((src/name).read_bytes()).hexdigest()
layout=get('GroveLayout',src)
crowns=layout['crowns']
assert sha('UpperGrove.blend')==get('GroveSignature',src)['master']
rain=get('RainContacts',src)
assert rain['signature']==sha('GroveLayout.json')
assert all(crowns[r['source']]['kind']==0 for r in rain['contacts'])
geom=get('Rainwood')
assert len(crowns)==geom['crowns']
assert geom['unsupported']==[] and geom['intercepted']==[]
bank=get('BankCheck')
assert bank['checkedForms']==sum(c['family']>=12 for c in crowns)*4
assert not bank['overlaps']
assert min(e[0] for e in bank['nearest'].values())>12
if (out/'FullBankCheck.json').exists():
    full=get('FullBankCheck')
    assert not full['overlaps']
    assert full['checkedForms']==sum(4 if c['family']>=12 else 3 for c in crowns)
    assert min(e[0] for e in full['nearest'].values())>12
    bank=full
roots=get('RootCheck')
assert roots['units']==roots['supported'] and not roots['unlinked']
run=get('RainBudget')
assert run['limit']>=geom['costs']['all']['triangles']
for view in run['summary']:
    assert view['max']<=run['limit']
    assert view['fullRefused']==0 and view['nearDowngrade']==0,view
    assert view['reverse']==0,view
print('Validated',len(crowns),'crowns',roots['units'],'attachments',bank['items'],'landmarks')
print('Geometry sweep',sum(c['frames'] for c in run['summary']),'samples in',len(run['summary']),'views',max(c['max'] for c in run['summary']),'triangles.')
if (out/'FlightClearance.json').is_file():
    flights=get('FlightClearance')
    code=(base/'Assets/Moss/LayersFlora/FourthFlight.cs').read_text('utf8')
    table='\n'.join(line for line in code.splitlines() if line.startswith('        Turn('))
    assert hashlib.sha256(table.encode()).hexdigest()==flights['table']
    assert flights['kept']==flights['requested'] and not flights['blocked']
    assert flights['wing_bound']<=1.08 and flights['guard']>1.08*1.128+.501+.214
    if (out/'FullBankCheck.json').is_file():assert flights['placements']==bank['items']
    print('Clear corridors',flights['kept'],'retained,',flights['moved'],'moved,',flights['samples'],'points.')
