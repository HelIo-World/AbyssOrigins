"""Generate a local annotated review page, using the original-resolution source as zoom."""
from Plates import *

SECTION={
 'Shelter':'隐居处 · 设定与场景',
 'Mitty':'米蒂 · 相关画面',
 'Episodes':'第一季 · 10–13 话',
 'Chapters':'漫画 · 第 20–27 话',
 'Nearby':'屋外 · 环境',
 'Cast':'人物镜头中的布景',
 'Supplemental':'补充 · 官方剧照与公开图',
}
ORDER=[19,8,17,16,22,20,11,15,1,3,18,21,2,12,4,5,6,24,23,13,14,7,9,10]
NOTES={
 19:'白日外观 · 单侧膜翼、三只非对称透孔、冠部草穗和木梯',
 8:'全屋剖面 · 入洞、动线、侧室与夹层',
 17:'主室设定 · 平面、床垫、草席、壁龛与后出口',
 16:'门厅设定 · 进门朝向、罐和编织篮、哨匣、帘子',
 22:'米蒂室与厨房 · 两个朝向、墙内储物、挂饰和干草药',
 20:'回望入口 · 蓝绿布帘、探险装备、书、背包',
 11:'主室日景 · 有罐子和枝叶的明亮圆壁龛、草床与圆席',
 15:'米蒂室夜间 · 月亮和星星挂饰、缝制布偶与旋纹地毯',
 1:'主室夜间 · 观察两排壁龛和低矮的床',
 3:'抵达隐居处 · 从暗苔隧道望见明绿的屋子',
 18:'漫画 · 小屋外观和周边高差',
 21:'漫画 · 小屋阴影与朝向',
 2:'漫画 · 来路洞口',
 12:'漫画 · 告别时的视线',
 4:'后院 · 大型根拱和下垂藤蔓，石头标记',
 5:'后院构图 · 拱根、起伏地势、石头分布',
 6:'漫画 · 屋后墓地',
 24:'林中草坡与墓碑间距',
 23:'后方草地长图 · 周围树根和空地',
 13:'漫画 · 林间送别处',
 14:'送别处 · 浅台、竹架、悬花和白色花带',
 7:'隐秘温泉 · 水位、洞内暖光',
 9:'通往温泉的路径 · 六角形结晶分叉',
 10:'漫画 · 温泉的岩腔分层',
}
GENERAL={
 'cast_129':'近景纠偏 · 灰黄竖石，前脸有窄沟，棱角崩损，旁侧石顶长苔和白花',
 'cast_189':'林地 · 台地边缘和植物密度',
 'supplemental_01':'昼 · 翼下横向平台和支架',
 'supplemental_02':'夜 · 薄翼支点和三个窗孔',
 'supplemental_03':'家居 · 书架高度、布袋悬挂位置',
 'supplemental_04':'多角度 · 入口、主室、壁龛与器具',
 'supplemental_05':'门帘反面和藤篮',
 'supplemental_06':'墓地 · 花、河岸和石阶',
 'supplemental_07':'巨人之杯 · 俯视水面占比和横向密度',
 'supplemental_08':'杯面 · 薄瀑、雾与卷蕨剪影',
 'nearby_06':'仰视 · 母株叶脉和下层副盘',
 'nearby_21':'巨杯盘面 · 轮缘长出的植物',
 'nearby_26':'不屈花草坡 · 远景的细流与光',
}
def dimensions(row):
    p=ROOT/row['path']
    d=sp.check_output([str(FFMPEG.with_name('ffprobe.exe')),'-loglevel','error','-select_streams','v:0',
            '-show_entries','stream=width,height','-of','csv=p=0',str(p)]).decode()
    w,h=map(int,d.strip().split(',')[:2])
    if w<1 or h<1:raise ValueError(row['id'])
    row['savedWidth']=w;row['savedHeight']=h
    if row.get('width',w)!=w or row.get('height',h)!=h:
        print('Check size',row['id'],w,h,row.get('width'),row.get('height'))
    row['title']=NOTES.get(int(row['id'].split('_')[1]),row['name']) if row['topic']=='Shelter' else GENERAL.get(row['id'],row['name'])
def make_page(rows):
    rows=sorted(rows,key=lambda r: (list(SECTION).index(r['topic']),ORDER.index(int(r['id'].split('_')[1])) if r['topic']=='Shelter' else int(r['id'].split('_')[1])))
    info={k:sum(r['topic']==k for r in rows) for k in SECTION}
    byted=sum(r['bytes'] for r in rows)/1.e6
    labels=['<button class="active" data-folder="Shelter">隐居处 24</button>']
    for k,count in info.items():
        if k=='Shelter':continue
        labels.append(f'<button data-folder="{k}">{SECTION[k]} {count}</button>')
    labels.append(f'<button data-folder="">全部 {len(rows)}</button>')
    def anchor(href,text):
        return f'<a target="_blank" rel="noopener noreferrer" href="{html.escape(href)}">{html.escape(text)}</a>'
    pieces=[]
    for r in rows:
        title=html.escape(r['title'])
        paths=' · '.join([anchor(u,'来源' if not j else '来源 '+str(j+1)) for j,u in enumerate(r['pages'])])
        link=anchor(r['filePage'],'文件页') if 'filePage' in r else ''
        data=html.escape(r['id']+' '+r['name']+' '+r['title'])
        pieces.append(f"""<article data-folder="{r['topic']}" data-search="{data}" {'hidden' if r['topic']!='Shelter' else ''}>
<a class="photo" href="{r['path']}" target="_blank" rel="noopener">
<img loading="lazy" src="{r['thumbnail']}" alt="{title}"></a>
<div><div class="id">{r['id']} &nbsp; · &nbsp; {r['savedWidth']} × {r['savedHeight']}</div>
<h2>{title}</h2><small>{paths} &nbsp;{link} &nbsp;{anchor(r['url'],'图源')}</small></div></article>""")
    head="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>隐居处 · 第四层参考图</title><style>
:root{color-scheme:dark;--m:#9fd9b4;--s:#c1cdbd;--p:#1d2a26;--g:#34453c}
*{box-sizing:border-box}body{margin:0;color:#edf4dd;background:#101917;font:16px/1.5 system-ui,"Microsoft YaHei",sans-serif}
header,nav,main{padding:0 clamp(17px,4vw,82px)}header{margin:38px 0 18px}h1{font-size:clamp(23px,3.9vw,46px);margin:4px 0;font-weight:630;letter-spacing:.06em}
p{margin:6px 0;color:var(--s);font-size:14px}nav{z-index:1;position:sticky;top:0;background:#101917fa;padding-top:12px;padding-bottom:14px;display:flex;flex-wrap:wrap;gap:7px}
button,input{border-radius:7px;background:var(--p);border:1px solid var(--g);font:inherit;color:inherit;padding:7px 11px;font-size:13px}
button{cursor:pointer}button:hover{color:var(--m)}button.active{background:#bedec6;color:#14251f}input{margin-left:auto;min-width:185px}
main{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(350px,100%),1fr));gap:14px;padding-bottom:48px}
article{border-radius:9px;overflow:hidden;background:var(--p);border:1px solid #283931}article[hidden]{display:none}
article:hover{border-color:var(--m)}article>div{padding:13px 15px}article img{display:block;width:100%;height:100%;object-fit:contain}
.photo{aspect-ratio:1.68;display:block;background:#09100e;cursor:zoom-in}h2{font-size:15px;font-weight:500;margin:4px 0 9px}
.id{font-size:12px;color:#b7c0ae;font-variant-numeric:tabular-nums;letter-spacing:.06em}a{color:var(--m);text-decoration-color:#427465}
small{font-size:12px}strong{color:#e4b97d} @media(max-width:740px){nav{position:initial}input{width:100%}}
</style>
<header><div class="id">ABYSS ORIGINS &nbsp; ／ &nbsp; 04 &nbsp; ／ &nbsp; 场景资料</div><h1>娜娜奇的隐居处</h1>
"""
    head+=f"""<p>当前资料库有 {len(rows)} 张本地参考图，共 {byted:.1f} MB。点击缩略图放大，标注的尺寸取自本地图片。 <a href="sources.csv">来源表</a></p>
<p>先看 <strong>19</strong> 号正面、<strong>08</strong> 号剖面和 <strong>16、17、22</strong> 号室内图。定位以实拍镜头和设定为主，人物图只为查看背景和相对尺度。</p>
<p>版权归原作者及各权利方。仅用于本地美术研究，独立于游戏资源。为避免意外外连，只有点击来源链接时才访问网站。</p></header>
<nav>{''.join(labels)}<input type="search" placeholder="在当前组搜索编号或标题" aria-label="搜索"></nav><main>"""
    end="""</main><script>
let folder='Shelter';const cards=Array.from(document.querySelectorAll('article'));const query=document.querySelector('input');const tabs=Array.from(document.querySelectorAll('button'));
function show(){for(const item of tabs) item.classList.toggle('active',item.dataset.folder===folder);
for(const item of cards) item.hidden=!!(folder&&item.dataset.folder!==folder)||!item.dataset.search.toLowerCase().includes(query.value.trim().toLowerCase());}
for(const item of tabs)item.addEventListener('click',()=>{folder=item.dataset.folder;query.value='';show();window.scrollTo(0,0);});query.addEventListener('input',show);
</script></html>"""
    (ROOT/'index.html').write_text(head+'\n'.join(pieces)+end,'utf-8')
if __name__=='__main__':
    rows=audit()
    for item in rows:dimensions(item)
    assert len(rows)==len({r['id'] for r in rows})
    write(ROOT/'index.json',rows)
    make_page(rows)
    print('VERIFIED',len(rows),'images',sum(r['bytes'] for r in rows),'bytes',len({r['sha256'] for r in rows}),'distinct')

