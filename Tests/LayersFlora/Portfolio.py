"""Assemble a local inspection page from the existing proof frames.
No image is re-encoded and no service or external font is required."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import json,os,struct
root=Path(__file__).resolve().parents[2]
proof=root/'Proof'
target=proof/'LayersFlora'
atlas=root/'Art/LayersFlora'
budget=json.loads((target/'RainBudget.json').read_text())
crests=json.loads((atlas/'GroveLayout.json').read_text())
full=json.loads((target/'FullBankCheck.json').read_text())
contacts=json.loads((atlas/'RainContacts.json').read_text())['contacts']
views=budget['summary']
flights=json.loads((target/'FlightClearance.json').read_text())
def latest(tag):
    found=list(proof.glob('*/'+tag+'.png'))
    return max(found,key=lambda p:p.stat().st_mtime) if found else None
images=[]
links=[]
def frame(tag,caption,big=False,unity=False):
    p=latest(tag) if unity else target/(tag+'.png')
    if p is None:return ''
    assert p.exists(),tag
    if tag in ('vegetation','wingbeats') and p.parent.name=='Sites01':return ''
    key=os.path.relpath(p,target).replace('\\','/')
    with p.open('rb') as f:
        magic=f.read(16)
        assert magic.startswith(b'\x89PNG')
        width,height=struct.unpack('>II',f.read(8))
    origin='Unity · '+p.parent.name if unity else 'D3D11 · 材质单测'
    mode='wide' if big else 'tile'
    label=escape(caption)
    number=len(images)+1
    images.append(key)
    return f'''<figure class="{mode}"><a class="proof" href="{key}">
        <img loading="{'eager' if number<=2 else 'lazy'}" src="{key}" alt="{label}" width="{width}" height="{height}"></a>
        <figcaption><span>{number:02d}　{label}</span><small>{origin}</small></figcaption></figure>'''
def section(tag,name,summary,*pictures):
    links.append((tag,name))
    return f'<section id="{tag}"><h2>{name}</h2><p>{summary}</p><div class="grid">'+''.join(pictures)+'</div></section>'
reef=section('rain','巨杯林','三层出口向下俯看，经过内岸和不屈花园，最后回望汇入石柱的垂根。实拍以孤立的杯林和天空检查尺度、瀑流与远近遮挡。',
    frame('banklook','内岸六景 · 叶缘、泄水和杯底',True,True),
    frame('highlands','深井六景 · 从高处的水盘到垂根',True,True),
    frame('cascades','落点近景 · 上游瀑流如何接到下游',True,True),
    frame('Pour-481','瀑流在水盘激起涟漪'),frame('Pour-636','叶脉间的水痕'))
creepers=section('leaf','扁蔓地带','从岸上和底部检查三处地标。小型鱿沿浅水层游动，卷须聚在背光面，棘刺从冠底沿肋脊下垂。',
    frame('creepers','三处地标 · 同一组光照下的选景',True,True),
    frame('Cradle','浅水产卵池'),frame('Eggs','卵壁和池沿'),
    frame('Silver','游动的鱿'),frame('Cluster','扁蔓群与分芽'),
    frame('Vault','主茎和下沿'),frame('Yellow','黄卷须'),
    frame('Thorns','棘刺带上缘'),frame('UnderThorns','仰视棘刺带'))
land=section('garden','花海与岸带','白花从整枝、宽瓣和卷蕊过渡到远景的成片颜色。单测使用替代地面与灯光，便于分辨花冠、草叶和距离层级。',
    frame('vegetation','不同高度与湿度的草木分布',True,True),
    frame('Meadow','花田平视'),frame('Low','低机位看叶层'),
    frame('Alto','草丘俯视'),frame('Petals','近处的花心'),
    frame('Fern','隐居处的卷蕨和菇丛'),frame('Stone','歪石柱林下的植被'),
    frame('Snow','冰带的稀草'),frame('Levels','距离层级对照'))
birds=section('wings','飞行生态',f"长翼水鸟的双翼和尾羽分开运动，四翅小虫沿着浅草和石岸短距离飞行。{flights['kept']} 群水鸟沿深井分层活动，其中 {flights['moved']} 群调整了回旋中心，绕开杯干、岸线和其他鸟群。",
    frame('wingbeats','水鸟与飞虫 · 两个飞行时刻',True,True),
    frame('Bank','斜向展翼'),frame('Pitch','转向'),frame('Glide','远望滑翔'),frame('Leaf','四翅叶虫'))
frost=section('cold','冰柱、菌台与霜脊','横向比较三段环境。冰层近看有微小气泡和错开的冻纹，湿石上是菌裙与赭色孢穗，靠近海面的脊线上是偏暖的羽霜。单件用统一环境光检查轮廓，碎片图中未绘制地面。',
    frame('FrostBanks','三处冷地 · 岩柱、崖唇和路边',True,True),
    frame('Cold-Pearl','冰柱根部的冰盏'),frame('Cold-Teeth','内岸冰檐'),
    frame('Cold-Tiers','层叠台菌'),frame('Cold-Ledge','石棱上的苔垫与孢穗'),
    frame('Cold-Hoar','风蚀的霜帽'),frame('Cold-Spines','朝着一侧生长的雪羽'),
    frame('Cold-Scales','青蓝碎冰'),frame('Cold-Hearth','浅色云母与黄孢苔'),
    frame('Cold-Fleece','霜壳和细羽'))
def row(name,key,unit):return f'<li><strong>{key:,}</strong><span>{name}{unit}</span></li>'
stats=(row('杯冠',len(crests['crowns']),'')+
       row('落水接点',len(contacts),'')+row('实装地标核对',full['items'],'处')+
       row('镜位估算',sum(x['frames'] for x in views),'个'))
nav=''.join(f'<a href="#{id}">{name}</a>' for id,name in links)
sheet='''<!DOCTYPE html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>第四层 · 巨杯与花海</title>
<style>
*{box-sizing:border-box}html{scroll-padding-top:5rem}body{background:#f5f4eb;color:#173c38;margin:0;font:16px/1.66 "Microsoft YaHei",system-ui,sans-serif}a{color:inherit;text-underline-offset:.25em}a:focus-visible,button:focus-visible{outline:3px solid #eb915f;outline-offset:3px}
header{background:#163b38;color:#f5f1dd;padding:3.2rem 0}header>div,main,nav>div,footer{max-width:1260px;width:94%;margin:auto}
b{letter-spacing:.1em;font-size:.8rem;color:#c5d9b1}h1,h2{font-family:"Source Han Serif CN","Songti SC","SimSun",serif;font-weight:600;margin:0;letter-spacing:.06em;line-height:1.35}h1{font-size:clamp(2.1rem,5vw,4.4rem);margin:.6rem 0 .8rem}h2{font-size:clamp(1.65rem,3vw,2.55rem)}
section{padding-top:2.4rem;margin-bottom:1.9rem}nav{position:sticky;top:0;background:#f5f4ebf5;z-index:5;border-bottom:1px solid #c6d3c8}nav>div{display:flex;gap:2em;overflow:auto;padding:1em 0}nav a{white-space:nowrap;text-decoration:none}nav a:hover,nav a[aria-current=true]{color:#9d4d22}
p{margin:.55rem 0 1.6rem;max-width:56em;color:#476760}ul{display:grid;grid-template-columns:repeat(4,1fr);margin:2rem 0 0;padding:0;list-style:none}
li{display:flex;flex-direction:column}li span{font-size:.9rem;color:#b0ccc7}strong{font-size:1.5rem;letter-spacing:.025em;font-weight:500;font-variant-numeric:tabular-nums}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:2.1rem 1.15rem}figure{min-width:0;margin:0}figure.wide{grid-column:1/-1}
.proof{display:block;background:#dfe7dc;cursor:zoom-in}.proof:hover img{opacity:.95}img{display:block;width:100%;height:auto}
figcaption{display:flex;flex-wrap:wrap;gap:.25em .75em;justify-content:space-between;margin-top:.6rem}small{color:#55736b}footer{border-top:1px solid #b7c7b9;padding:2rem 0 3rem}
dialog{background:#102925;color:#faf4e3;border:0;margin:auto;max-width:98vw;max-height:98dvh;padding:.9rem}dialog::backdrop{background:#081b1bef}dialog img{width:auto;max-width:93vw;max-height:80vh;margin:auto}dialog>div{display:flex;align-items:center;gap:.85em;flex-wrap:wrap;margin-top:.7rem}dialog span{flex:1}button{font:inherit;color:inherit;border:1px solid #699d91;padding:.18rem .65rem;cursor:pointer;background:none}button:hover{background:#25554e}
@media(max-width:680px){.grid,ul{grid-template-columns:1fr}ul{grid-template-columns:1fr 1fr;gap:.9em}nav>div{gap:1rem;font-size:.86rem}header{padding:2rem 0}dialog span{min-width:100%}dialog img{max-height:66vh;max-width:90vw}}
</style><header><div><b>第四层　/　环境美术检查</b><h1>巨杯与花海</h1>点击图片放大。左右方向键翻页，Esc 退出。<ul>'''+stats+'''</ul></div></header>
<nav><div>'''+nav+'''<a href="#notes">测量范围</a></div></nav><main>'''+reef+creepers+land+birds+frost+'''</main>
<footer id="notes"><h2>测量范围</h2><p>实拍取自 Unity 隐藏批处理。材质单测取自独立的 D3D11 离屏渲染。镜位统计只估算杯林提交的三角面，完整地图的帧耗另行测量。</p>
<a href="RainBudget.json">沿路估算</a>　<a href="FullBankCheck.json">近岸净空</a>　<a href="RootCheck.json">支撑连通</a>　<a href="Traverse.txt">植被更新</a>　<a href="../../Art/LayersFlora/README.md">制作记录</a>　<a href="#rain">回到巨杯林</a></footer>
<dialog id="preview"><img alt=""><div><span></span><button id="prev" aria-label="上一幅">←</button><button id="next" aria-label="下一幅">→</button><a target="_blank" rel="noopener">原图</a><button id="exit">关闭</button></div></dialog>
<script>
const frames=[...document.querySelectorAll(".proof")], panel=document.querySelector("#preview")
let index=0
function show(id){
 index=(id+frames.length)%frames.length
 const a=frames[index],i=panel.querySelector("img")
 i.src=a.href
 i.alt=a.firstElementChild.alt
 panel.querySelector("a").href=a.href
 panel.querySelector("span").textContent=(index+1)+" / "+frames.length+"　"+i.alt
}
if(panel.showModal){
 frames.forEach((a,k)=>a.onclick=(e)=>{if(e.ctrlKey||e.metaKey)return;e.preventDefault();show(k);panel.showModal()})
 document.querySelector("#prev").onclick=()=>show(index-1)
 document.querySelector("#next").onclick=()=>show(index+1)
 document.querySelector("#exit").onclick=()=>panel.close()
 panel.onkeydown=e=>{if(e.key==="ArrowLeft")show(index-1);if(e.key==="ArrowRight")show(index+1)}
}
</script></html>'''
class Verify(HTMLParser):
    count=0
    def handle_starttag(self,tag,pairs):
        props=dict(pairs)
        if tag=='img':self.count+=1
        for attr in ('href','src'):
            if attr not in props:continue
            value=props[attr]
            if value.startswith('#'):assert 'id="'+value[1:]+'"' in sheet
            else:assert (target/value).is_file(),value
verifier=Verify()
verifier.feed(sheet)
assert verifier.count==len(images)+1 and len(images)>=20
(target/'index.html').write_text(sheet,encoding='utf8')
print(len(images),'linked plates, all links verified.')