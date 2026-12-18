"""Offline index of the verified MSH1 readbacks and actual prefab sources."""
from pathlib import Path
import json,re
D=Path(__file__).resolve().parents[2]
ROOT=D/'Proof'/'Goblet'
DAT=json.loads((ROOT/'library.json').read_text('utf8'))
groups=[
('巨人之杯','Basin Shallow Fan Bud'),
('隐居处','Hideout Spring Elder Vault Marker Resting'),
('杯岸生态','Coil Fern Spore Glow Fortitude Lichen'),
('断层和海界','Chute Slate Wave Fossil Crystal Spiral Crooked Support Tide')]
titles={
'Basin':'蓄水母杯','Shallow':'可涉水浅杯','Fan':'展叶巨杯','Bud':'幼杯',
'Hideout':'娜娜奇的隐居处','Spring':'老兽秘汤','Elder':'水源古木','Vault':'后花园根廊',
'Marker':'苔石与白花','Resting':'竹架送别处','Fortitude':'不屈之花','Coil':'卷叶大蕨',
'Fern':'新生蕨尖','Spore':'寄生水菌','Glow':'幼年水菌','Lichen':'向阳苔石',
'Chute':'第三层出口','Slate':'冷湿洞岩','Crystal':'死晶洞','Spiral':'螺旋冰柱',
'Crooked':'歪曲石柱','Tide':'第五层入口','Wave':'万年浪墙','Fossil':'钢化石群','Support':'结晶水支柱'}
links={
'Wave':'tidecrestWave_1 tidecrestWave_2 tidecrestWave_3',
'Fossil':'oreFossil_1 oreFossil_2 oreFossil_3',
'Support':'barrierSupport_1 barrierSupport_2 barrierSupport_3',
'Basin':'crownBasin_1 lilyBasin_2 lilyBasin_4',
'Shallow':'ivyShallow_1','Bud':'crownBud_1','Fan':'ivyFan_1',
'Hideout':'tuftHideout_1 leafyHideout_2 tuftHideout_3 leafyHideout_4',
'Spiral':'heli3Spiral_1','Crystal':'heli3Crystal_1','Crooked':'glenCrooked_1 glenCrooked_2',
'Tide':'sea2Tide_1','Chute':'curd2Chute_1','Elder':'woodyElder_1','Vault':'woodyVault_1',
'Spring':'cascadeSpring_0 cascadeSpring_1','Spore':'lilacSpore_0','Glow':'lilacGlow_0','Fern':'lilacFern_0','Coil':'eddyCoil_1'
}

# Use the C# camera sheet order, not a second manually-maintained manifest.
assets=D/'Assets'/'Moss'/'Goblet'
spec=(assets/'Editor'/'SiteLook.cs').read_text('utf-8-sig').split('string[]> Regions =')[1].split('};')[0]
sites={group:re.findall(r'"(\w+)"',items) for group,items in re.findall(r'\["(\w+)"\]\s*=\s*new\[\]\{([^}]+)\}',spec)}
assert sorted(n for row in sites.values() for n in row)==sorted(titles)
atlas={}
rooms=[]
home_sheets={}
for group,items in sites.items():
    for tag in (['Home','HomeDetail'] if group=='Hideout' else ['Goblet-'+group]):
        source=max((assets/'Patina.hlsl').stat().st_mtime,*[(assets/'Mesh'/(n+'.meshbin')).stat().st_mtime for n in items])
        latest=max((f for f in ROOT.parent.glob('*/'+tag+'.png') if re.fullmatch(r'[\w.-]+',f.parent.name)),key=lambda f:f.stat().st_mtime,default=None)
        if not latest:continue
        src='../'+latest.parent.name+'/'+latest.name
        stale=latest.stat().st_mtime<source
        if group=='Hideout':home_sheets[tag]=(src,latest.parent.name)
        label='上轮实拍' if stale else 'Unity 实拍'
        kind='门厅与室内' if tag=='Home' else '陈设与登梯' if tag=='HomeDetail' else ' · '.join(titles[n] for n in items)
        rooms.append(f'<figure><a href="{src}"><img src="{src}" loading="lazy" alt="{kind}"></a><figcaption>{kind}　{label}　{latest.parent.name}</figcaption></figure>')
        for rank,n in enumerate(items):
            caption=('室内全景' if tag=='Home' else '局部特写') if group=='Hideout' else f'第 {rank+1} 行'
            atlas.setdefault(n,[]).append(f'<a href="{src}">{label} · {caption}</a>')
def engine():
    if not rooms:return ''
    return '<section id="unity"><small>UNITY · STUDY</small><h2>独立打光实拍</h2><p>点击查看全尺寸。每排为同一地标的三个机位。小屋的外景、房间及局部另外分两页。标有上轮的图片早于最近的几何或着色更新。</p><div class="tiles">' + ''.join(rooms) + '</div></section>'

def comparison():
    if not {'Home','HomeDetail'}<=home_sheets.keys():return ''
    source=D/'References'/'Hideout'
    refs=source/'index.json'
    if not refs.is_file():return ''
    paths={e['id']:e['path'] for e in json.loads(refs.read_text('utf-8-sig'))}
    panel=[
       ('19','Home',0,'正门和屋冠','对照球形外廓、左右不对称窗洞、入口和右侧膜棚。地面的反照在棚拍中由屋底的绿光表现。'),
       ('21','Home',1,'木梯与斜窗','梯面按角色通行加宽，房间与圆窗的尺度根据剖面估算。'),
       ('11','Home',2,'客厅与壁龛','进门能看到草席、蓝被和暖色灯龛。镜头退到门口，便于同时检查两侧门洞。'),
       ('20','HomeDetail',0,'室内回望','视线朝入口，从室内看向书架、背包、右侧陶罐和藤编篮。'),
       ('22','Home',4,'厨房支路','对照图左侧为米蒂的房间，右侧画厨房。铜锅、烧水壶和柜台位于通道两侧。'),
       ('15','HomeDetail',5,'月帐与旋纹毯','参考夜景中的布偶、织物和青灯。室内保留更多漫反射，方便在游戏中辨认物品。')]
    out='<section id="lodge"><small>NANACHI’S HIDEOUT</small><h2>隐居处对照</h2><p>参考画面与棚拍视角略有差别。图片只供美术核对，点击可打开参考原图或整页 Unity 实拍。</p>'
    for index,board,cell,title,caption in panel:
        key='shelter_'+index
        thumb='../..'+'/References/Hideout/Thumbnails/'+key+'.jpg'
        if key not in paths or not (ROOT/thumb).is_file():continue
        target='../../References/Hideout/'+paths[key]
        src,stamp=home_sheets[board]
        x,y=cell%2,cell//2
        out+=f'<article class="comparison"><h3>{title}</h3><div class="pair">'
        out+=f'<figure><a class="art" href="{target}"><img src="{thumb}" alt="{title}设定" loading="lazy"></a><figcaption>参考　{key}</figcaption></figure>'
        out+=f'<figure><a class="game" href="{src}"><img src="{src}" style="left:-{x*100}%;top:-{y*100}%" alt="{title}实拍" loading="lazy"></a><figcaption>Unity　{stamp} / {board}　{cell+1}</figcaption></figure>'
        out+=f'</div><p>{caption}</p></article>'
    return out+'</section>'

def top():
    buttons=''.join(f'<a href="#g{i}">{title}</a>' for i,(title,members) in enumerate(groups))
    if home_sheets:buttons+='<a href="#lodge">隐居处对照</a>'
    if rooms:buttons+='<a href="#unity">Unity 实拍</a>'
    return '''<!doctype html><html lang="zh"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>巨人之杯 · 第四层地标</title>
<style>
:root{color-scheme:dark;--ink:#ebeee1;--pine:#12241f;--sprig:#a2c4b2;--brass:#edcc89}
*{box-sizing:border-box}body{margin:0 auto;padding:0 5vw 36px;font:16px/1.71 system-ui,sans-serif;background:var(--pine);color:var(--ink);max-width:1620px}
header{padding:4vw 0 2vw;border-bottom:1px solid #48675d}header p{max-width:55em}h1,h2{font:500 clamp(27px,4.3vw,58px)/1.4 Georgia,"Songti SC","SimSun",serif;margin:.28em 0 .08em}h2{font-size:clamp(23px,2.7vw,37px)}
h3{font-weight:580;margin:0;font-size:1.13em}small,figcaption,p,footer{color:var(--sprig)}small{font-size:.819rem;letter-spacing:.08em}
a{color:var(--brass);text-decoration-color:#6e7456;text-underline-offset:.27em}
a:hover{color:white}nav{display:flex;flex-wrap:wrap;gap:1.4rem;position:sticky;top:0;padding:.72rem 0;background:#12241ff5;z-index:2}
nav a{text-decoration:none}section{scroll-margin-top:5rem;padding-top:1.4em}.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(490px,100%),1fr));gap:1.4em 2.41em}article{padding:1.35em 0;border-top:1px solid #436055;margin-top:1rem}.pair{display:grid;grid-template-columns:1fr 1fr;gap:.48em}
figure{margin:0}figcaption,.aside{font-size:.86rem;font-variant-numeric:tabular-nums}.aside{display:flex;flex-wrap:wrap;gap:.9em;margin:.69rem 0}img{display:block;width:100%;height:auto;border-radius:4px}h3 small{margin-left:.54em;font-weight:400}footer{margin-top:2rem;padding:1rem 0;border-top:1px solid #48675d}
.comparison .pair{margin-top:1rem;gap:1.1em}.art,.game{display:block;position:relative;aspect-ratio:760/477;overflow:hidden;border-radius:4px;background:#081712}.art img{height:100%;object-fit:contain}.game img{position:absolute;width:200%;height:300%;max-width:none}.comparison p{margin:.55rem 0 0}.comparison article{margin-top:.5rem}
@media(max-width:720px){.comparison .pair{grid-template-columns:1fr}.comparison .pair figure{max-width:100%}}@media(max-width:540px){nav{font-size:.88rem;gap:.66rem}header{padding-top:1rem}}
</style>
<header><small>ABYSS ORIGINS　/　DEPTH 04</small>
<h1>巨人之杯</h1>
<p>同一机位核对 25 组地标在近、远两档的轮廓与形体。每组图均用 Blender 离屏读回游戏导出的网格。引擎里的水纹、雾气、曲面笔触、角色和环境光另见整层实拍。点击画面可查看原尺寸。</p>
<p><a href="../../Art/Goblet/说明.md">原画依据与通行范围</a>　<a href="../../References/Hideout/index.html">小屋设定图册</a>　<a href="library.json">网格与体量</a>　<a href="clearance.json">步行核查</a>　<a href="sills.json">净空核查</a></p></header>
<nav>'''+buttons+'</nav>'
def card(name):
    meta=DAT['entries'][name]
    out=f'<article><h3>{titles[name]}<small>{name}</small></h3><div class="pair">'
    for i,level,label in ((0,'full','近景'),(1,'low','远景')):
        src=f'lod{i}_{name}_0.png'
        if not (ROOT/src).exists():raise FileNotFoundError(src)
        out+=f'<figure><a href="{src}"><img src="{src}" alt="{titles[name]}{label}" loading="lazy"></a><figcaption>{label}　{meta[level]["triangles"]:,} 三角面</figcaption></figure>'
    size=sum(meta[level]['bytes'] for level in ('full','low'))/1000000
    out+=f'</div><div class="aside"><a href="../../Art/Goblet/{name}.blend">可编辑母版</a><span>{size:.2f} MB</span>'
    if (D/f'Assets/Resources/Goblet/{name}.prefab').is_file():
        out+=f'<a href="../../Assets/Resources/Goblet/{name}.prefab">预制体</a>'
    out+=''.join(atlas.get(name,[]))
    for k,other in enumerate(links.get(name,'').split()):
        if (ROOT/(other+'.png')).exists():out+=f'<a href="{other}.png">视角 {k+2}</a>'
    return out+'</div></article>'
def write():
    body=top();seen=[]
    for k,(label,members) in enumerate(groups):
        body+=f'<section id="g{k}"><small>0{k+1} / 04</small><h2>{label}</h2><div class="tiles">'
        for name in members.split():
            seen.append(name);body+=card(name)
        body+='</div></section>'
    assert sorted(seen)==sorted(DAT['entries'])==sorted(titles)
    body+=comparison()+engine()
    mb=DAT['totalBytes']/1000000
    body+=f'<footer>全部网格约 {mb:.2f} MB。各组进入主场景后由距离选择显示档位，网格合计数据不等于每帧开销。额外视角为制作过程中的离屏检查图。</footer></html>'
    (ROOT/'index.html').write_text(body,'utf-8')
    print('Readback gallery',len(seen),mb)
if __name__=='__main__':write()
