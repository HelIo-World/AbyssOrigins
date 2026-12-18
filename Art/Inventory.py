from pathlib import Path
import sys,numpy as np,json
folder=Path(__file__).parent
sys.path.insert(0,str(folder))
import Traveler
import Form
Traveler.assemble()
items=[]
for i,a in enumerate(Form.data):
    p=a['p']
    if i==0: print('record',list(a.keys()))
    items.append([i,a['name'],a.get('group','?'),a.get('kind',0),len(p),np.round(p.min(0),1).tolist(),np.round(p.max(0),1).tolist()])
(folder/'Blocks.json').write_text(json.dumps(items,default=str,ensure_ascii=False),encoding='utf8')
print(len(items),sum(i[4] for i in items))

