"""Draws every card on my GitHub profile.

Run by .github/workflows/profile.yml. It reads my latest public commits and my
contribution calendar from the GitHub API, then writes the pictures to assets/.
"""
import datetime as dt
import hashlib, html, json, os, pathlib, random, re, sys, urllib.request
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

USER = 'satishreddykarri'
HERE = pathlib.Path(__file__).parent
OUT = HERE.parent / 'assets'
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

# Messages that say nothing: GitHub's defaults for edits made in the browser.
DULL = re.compile(r"^(merge\b|(update|create|delete|rename|updated|added) \S*(readme|\.\w{2,5})\S*( file)?$|add files via upload|initial commit|first commit|update print statement)", re.I)


def api(path, body=None):
    req = urllib.request.Request('https://api.github.com' + path, data=json.dumps(body).encode() if body else None,
                                 headers={'Authorization': 'Bearer ' + os.environ['GH_TOKEN'], 'Accept': 'application/vnd.github+json'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def latest_commits(api=api, n=5):
    """My newest commits across my public repos, leaving out this one."""
    found, seen = [], set()
    repos = [r for r in api(f'/users/{USER}/repos?sort=pushed&per_page=30')
             if not r['fork'] and not r['private'] and r['name'] != USER and r['size']]
    for repo in repos[:15]:
        for c in api(f"/repos/{repo['full_name']}/commits?per_page=100"):
            # GitHub's ?author= filter misses some of my commits, so check each one here.
            if (c['author'] or {}).get('login') != USER:
                continue
            msg = c['commit']['message'].split('\n')[0].strip()
            if len(c['parents']) > 1 or DULL.match(msg) or (repo['name'], msg) in seen:
                continue
            seen.add((repo['name'], msg))
            msg = re.sub(r'^(feat|fix|chore|docs|refactor|test|style|perf|ci|build)(\(.*?\))?!?:\s*', '', msg)
            found.append({'sha': c['sha'][:7], 'msg': msg[:1].upper() + msg[1:], 'repo': repo['name'], 'at': c['commit']['author']['date']})
    return sorted(found, key=lambda c: c['at'], reverse=True)[:n]


def calendar(api=api):
    q = 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'
    cal = api('/graphql', {'query': q, 'variables': {'u': USER}})['data']['user']['contributionsCollection']['contributionCalendar']
    return {'total': cal['totalContributions'], 'days': [[d['date'], d['contributionCount']] for w in cal['weeks'] for d in w['contributionDays']]}


def draw(data):
    FF={w:TTFont(HERE/f'fonts/jetbrains-mono-latin-{w}-normal.woff2') for w in(500,800)}
    def tx(s,x,y,z,c,w=500,a='s'):
        f=FF[w];gs,cm,k=f.getGlyphSet(),f.getBestCmap(),z/f['head'].unitsPerEm;adv=gs['a'].width*k
        x-= {'s':0,'e':adv*len(s),'m':adv*len(s)/2}[a];o=[]
        for ch in s:
            if ch!=' ' and ord(ch) in cm:
                p=SVGPathPen(gs,ntos=lambda v:('%.1f'%v).rstrip('0').rstrip('.'));gs[cm[ord(ch)]].draw(TransformPen(p,(k,0,0,-k,x,y)));o.append(p.getCommands())
            x+=adv
        return f'<path fill="{c}" d="{"".join(o)}"/>'
    wid=lambda s,z:len(s)*z*.6
    TH={'dark':dict(bg='#030a06',ed='#0f3d22',fg='#e8fff0',mu='#7fa890',e='#0b2114',g=['#0b2114','#0d4f28','#13803d','#1fc25a','#5dff96'],hi='#3dfc82',gl=.75),
        'light':dict(bg='#f3fbf5',ed='#b9dfc6',fg='#0c2616',mu='#4c6b58',e='#deefe3',g=['#deefe3','#a5dcb7','#54ba79','#168a45','#0a5c2c'],hi='#0b7a3b',gl=0)}
    W=840
    def card(name,h,title,body,css='',w=W):
        for m,t in TH.items():
            random.seed(name);b=body(t)
            (OUT/f'{name}-{m}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t"><title id="t">{html.escape(title)}</title><style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style><defs><filter id="gl" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="9"/></filter></defs><rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="12" fill="{t["bg"]}" stroke="{t["ed"]}" stroke-width="1.5"/>{b}</svg>\n')
    sq=lambda x,y,s,c,ex='':f'<rect x="{x:g}" y="{y:g}" width="{s:g}" height="{s:g}" rx="{max(1,s*.12):.1f}" fill="{c}" {ex}/>'
    def head(t,a,cmd): return sq(28,26,16,t['hi'])+tx(a,56,42,24,t['fg'],800)+tx(cmd,56+wid(a,24)+16,41,19,t['mu'])
    G={'S':'01111 10000 10000 01110 00001 00001 11110','A':'01110 10001 10001 11111 10001 10001 10001','T':'11111 00100 00100 00100 00100 00100 00100','I':'111 010 010 010 010 010 111','H':'10001 10001 10001 11111 10001 10001 10001'}
    # ---------------- hero
    def hero(t):
        o=[];P=23.4;S=20;X0=(W-33*P)/2+1;Y0=62
        for i in range(46):   # drifting columns of squares behind the name
            x=14+random.randint(0,57)*14;n=random.randint(3,8);d=random.uniform(6,13)
            o.append(f'<g class="rn" style="animation-duration:{d:.1f}s;animation-delay:-{random.uniform(0,13):.1f}s">'+''.join(sq(x,-14*j-14,10,t['g'][1 if j else 2],f'opacity="{max(.12,.6-j*.09):.2f}"') for j in range(n))+'</g>')
        c=0;L=[]
        for ch in 'SATISH':
            rows=G[ch].split()
            for r,row in enumerate(rows):
                for j,v in enumerate(row):
                    if v=='1':L.append((c+j,r))
            c+=len(rows[0])+1
        if t['gl']: o.append(f'<g class="gw" filter="url(#gl)" opacity="{t["gl"]}">'+''.join(sq(X0+a*P,Y0+r*P,S,t['g'][3]) for a,r in L)+'</g>')
        for a,r in L:
            dx,dy=random.uniform(-380,380),random.uniform(-190,230);de=.15+a*.028+random.random()*.35
            o.append(f'<g class="fly" style="--x:{dx:.0f}px;--y:{dy:.0f}px;--r:{random.randint(-200,200)}deg;animation-delay:{de:.2f}s">'+sq(X0+a*P,Y0+r*P,S,t['g'][3 if random.random()<.62 else 4 if t['gl'] else 2])+f'<rect class="wv" style="animation-delay:{3+(a+r)*.05:.2f}s" x="{X0+a*P:g}" y="{Y0+r*P:g}" width="{S}" height="{S}" rx="2.4" fill="{"#eafff1" if t["gl"] else t["g"][4]}" opacity="0"/></g>')
        o.append(f'<rect x="1.5" y="246" width="{W-3}" height="92" fill="{t["bg"]}" opacity=".86"/>')
        s1='Backend developer at Digno Solutions';s2='I trace bugs back to where they started.'
        o.append(tx(s1,34,283,29,t['fg'],800)+tx(s2,34,319,24,t['hi']))
        o.append(f'<rect class="cu" x="{36+wid(s2,24)+4:.0f}" y="299" width="13" height="25" fill="{t["hi"]}"/>');return ''.join(o)
    card('hero',352,'SATISH, written in glowing green squares. Backend developer at Digno Solutions. I trace bugs back to where they started.',hero,
    '.fly{transform-box:fill-box;transform-origin:50% 50%;animation:fly 1.7s cubic-bezier(.2,.85,.25,1) backwards}@keyframes fly{0%{opacity:0;transform:translate(var(--x),var(--y)) rotate(var(--r)) scale(.5)}25%{opacity:1}}.wv{animation:wv 5s infinite}@keyframes wv{0%,14%,100%{opacity:0}5%{opacity:.9}}.gw{animation:gw 1.4s 1.5s backwards}@keyframes gw{from{opacity:0}}.rn{animation:rn linear infinite}@keyframes rn{to{transform:translateY(480px)}}.cu{animation:cu 1.1s step-end infinite}@keyframes cu{50%{opacity:0}}')
    # ---------------- about
    LOG=data['commits'];RH=64
    def fit(s,n=48):
        return s if len(s)<=n else s[:n-2].rsplit(' ',1)[0].rstrip(' ,;:.-(')+' ...'
    def when(a): d=dt.datetime.fromisoformat(a.replace('Z','+00:00')).astimezone(IST);return f'{d.day} {d:%b %Y}'
    def about(t):
        o=[head(t,'about','git log --graph')];n=len(LOG);y=lambda i:92+i*RH
        if n>1:o.append(f'<path class="ln" pathLength="1" d="M41 {y(n-1)}V{y(0)}" stroke="{t["g"][3]}" stroke-width="4" fill="none"/>')
        for i,c in enumerate(LOG):
            o.append(f'<g class="rw" style="animation-delay:{.3+(n-1-i)*.24:.2f}s">'+(f'<rect class="pu" x="29" y="{y(0)-12}" width="24" height="24" rx="4" fill="none" stroke="{t["hi"]}" stroke-width="4"/>' if i==0 else '')+sq(33,y(i)-8,16,t['hi'] if i==0 else t['g'][3])+tx(c['sha'],68,y(i)+7,20,t['mu'])+tx(fit(c['msg'],46 if i==0 else 48),168,y(i)+7,22,t['fg'],800 if i==0 else 500)+tx(c['repo'][:34],168,y(i)+31,17,t['hi'])+tx(when(c['at']),168+wid(c['repo'][:34],17)+16,y(i)+31,17,t['mu'])+'</g>')
        return ''.join(o)
    card('about',92+(len(LOG)-1)*RH+56,'My latest commits: '+'; '.join(f"{c['msg']} ({c['repo']}, {when(c['at'])})" for c in LOG),about,'.ln{stroke-dasharray:1;animation:ln 1.7s .2s linear backwards}@keyframes ln{from{stroke-dashoffset:1}}.rw{animation:rw .4s ease-out backwards}@keyframes rw{from{opacity:0;transform:translateX(-12px)}}.pu{transform-box:fill-box;transform-origin:50% 50%;animation:pu 2s infinite}@keyframes pu{70%,100%{opacity:0;transform:scale(1.7)}}')
    # ---------------- stack: my own 9x9 icons
    IC={'Go':'......... ......... 11..1.... .11..1... 1.11..1.. .11..1... 11..1.... ......... .........',
    'Gin':'1111111.1 1.....11. .1...1... ..1.1.... ...1..... ...1..... ...1..... ...1..... .11111...',
    'Postgres':'.1111111. 1.......1 .1111111. 1.......1 .1111111. 1.......1 1.......1 1.......1 .1111111.',
    'Docker':'......... ...11.... ...11.... 11.11.11. 11.11.11. ......... 111111111 .1111111. ..11111..',
    'REST':'..11.11.. .1.....1. .1.....1. .1.....1. 1...1...1 .1.....1. .1.....1. .1.....1. ..11.11..',
    'MongoDB':'111111... 1....11.. 1.11.111. 1......1. 1.1111.1. 1......1. 1.1111.1. 1......1. 11111111.',
    'Git':'.11...... .11...... ..1...... ..1..11.. ..1..11.. ..1.1.... ..11..... .11...... .11......',
    'Actions':'..11111.. .1.....1. 1..1....1 1..11...1 1..111..1 1..11...1 1..1....1 .1.....1. ..11111..',
    'Python':'......... 1...1.... .1...1... ..1...1.. ...1...1. ..1...1.. .1...1... 1...1.... .........',
    'OpenCV':'......... ..11111.. .1.....1. 1..111..1 1..111..1 1..111..1 .1.....1. ..11111.. .........',
    'YOLOv8':'111...111 1.......1 1..111..1 ..11111.. ..11111.. ..11111.. 1..111..1 1.......1 111...111',
    'LangGraph':'...111... ...111... ....1.... ...1.1... ..1...1.. .1.....1. 111...111 111...111 111...111',
    'JavaScript':'......... ..1...1.. .1.....1. 1.......1 1.......1 1.......1 .1.....1. ..1...1.. .........',
    'React':'111111111 1.1.1...1 111111111 1.......1 1.111...1 1.111.1.1 1.111.1.1 1.......1 111111111',
    'Flutter':'.1111111. .1.....1. .1.....1. .1.....1. .1.....1. .1.....1. .1111111. .1..1..1. .1111111.',
    'Postman':'........1 ......111 ....11.11 ..11..11. 11...1.1. .111..1.. ...1..1.. ...1.1... ....1....'}
    def stack(t):
        o=[head(t,'stack',f'ls ~/stack | wc -l  {len(IC)}')];cw=98
        for i,(n,g) in enumerate(IC.items()):
            c,r=i%8,i//8;x=28+c*cw;y=70+r*124;cells=[(a,b) for b,row in enumerate(g.split()) for a,v in enumerate(row) if v=='1']
            o.append(f'<g class="ti" style="animation-delay:{.1+i*.07:.2f}s"><rect x="{x}" y="{y}" width="{cw-10}" height="112" rx="8" fill="{t["e"]}" opacity=".55"/>'+''.join(sq(x+18+a*5.9,y+15+b*5.9,5,t['g'][3] if (a+b)%4 else t['g'][4] if t['gl'] else t['g'][2]) for a,b in cells)+tx(n,x+(cw-10)/2,y+98,15.5 if len(n)<9 else 14,t['fg'],500,'m')+'</g>')
            o.append(f'<rect class="sh" style="animation-delay:{2+c*.12+r*.3:.2f}s" x="{x}" y="{y}" width="{cw-10}" height="112" rx="8" fill="none" stroke="{t["hi"]}" stroke-width="2" opacity="0"/>')
        return ''.join(o)
    card('stack',330,'Stack: '+', '.join(IC),stack,'.ti{animation:ti .5s cubic-bezier(.2,1.4,.4,1) backwards;transform-box:fill-box;transform-origin:50% 100%}@keyframes ti{from{opacity:0;transform:translateY(24px) scale(.85)}}.sh{animation:sh 6s infinite}@keyframes sh{0%,12%,100%{opacity:0}5%{opacity:1}}')
    # ---------------- stats, all from the public contribution calendar
    days=[(dt.date.fromisoformat(d),n) for d,n in data['days']];total=data['total'];off=(days[0][0].weekday()+1)%7
    best=cur=0
    for _,n in days: cur=cur+1 if n else 0;best=max(best,cur)
    run=0
    for _,n in reversed(days if days[-1][1] else days[:-1]):   # today may still be empty
        if not n:break
        run+=1
    mon={}
    for d,n in days: mon[(d.year,d.month)]=mon.get((d.year,d.month),0)+n
    mon=dict(sorted(mon.items())[-12:])
    MN='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
    def stats(t):
        o=[head(t,'stats','contributions by month')];B=14;mx=max(1,*mon.values())
        for i,(ym,v) in enumerate(mon.items()):
            m=MN[ym[1]-1];x=30+i*46;k=max(1 if v else 0,round(v/mx*B))
            for j in range(B):
                y=258-j*14
                o.append(f'<rect x="{x}" y="{y}" width="36" height="11" rx="2" fill="{t["e"]}"/>')
                if j<k:o.append(f'<rect class="bk" style="animation-delay:{.2+i*.08+j*.05:.2f}s" x="{x}" y="{y}" width="36" height="11" rx="2" fill="{t["g"][4 if j==k-1 and t["gl"] else 3]}"/>')
            o.append(tx(m,x+18,293,16,t['fg'] if i==11 else t['mu'],800 if i==11 else 500,'m'))
        for i,(a,b) in enumerate(((str(total),'contributions'),(str(run),'day streak') if run>1 else (str(best),'day best streak'),('400+','LeetCode solved'))):
            o.append(tx(a,812,104+i*78,42,t['hi'],800,'e')+tx(b,812,128+i*78,18,t['mu'],500,'e'))
        return ''.join(o)
    card('stats',316,f'{total} contributions in the last year, a best streak of {best} days, 400+ LeetCode problems solved',stats,'.bk{animation:bk .35s ease-out backwards}@keyframes bk{from{opacity:0;transform:translateY(-60px)}}')
    def lvl(n): return 0 if n==0 else 1 if n<=3 else 2 if n<=9 else 3 if n<=30 else 4
    def streak(t):
        o=[head(t,'streak','the last 12 months')+(tx(f'{run} day streak',812,42,24,t['hi'],800,'e') if run>1 else '')];P=14.7;S=12.2;pm=None
        for i,(d,n) in enumerate(days):
            w,r=(i+off)//7,(i+off)%7;x=29+w*P;y=88+r*P
            if r==0 and d.month!=pm:
                if pm and w<51:o.append(tx(MN[d.month-1],x,78,15,t['mu']))
                pm=d.month
            l=lvl(n);o.append(sq(x,y,S,t['g'][l],f'class="ce" style="animation-delay:{.1+w*.025:.2f}s"' if l else ''))
        o.append(f'<g class="sc">'+''.join(f'<rect x="{29-3*P+k*P:.1f}" y="88" width="{S}" height="{7*P-2.5:.1f}" rx="2" fill="{t["hi"]}" opacity="{.12+.16*k}"/>' for k in range(3))+'</g>')
        return f'<clipPath id="q"><rect x="28" y="60" width="784" height="140"/></clipPath>'+o[0]+'<g clip-path="url(#q)">'+''.join(o[1:])+'</g>'
    card('streak',212,f'Contribution calendar: {total} contributions in the last 12 months',streak,'.ce{animation:ce .4s backwards}@keyframes ce{from{opacity:0}}.sc{animation:sc 7s 1.8s linear infinite backwards}@keyframes sc{0%{transform:none}60%,100%{transform:translateX(860px)}}')
    # ---------------- projects
    PR=[('shortlab','ShortLab',['Short links, custom aliases','and click counts.'],'Go','Gin PostgreSQL Docker'),('movies','Movie Recommendation',['A REST API that suggests','films from your ratings.'],'Go','Gin GORM PostgreSQL'),('tree','Agentic Tree',['Type plain English and AI','agents edit a binary tree.'],'Python','LangGraph React'),('traffic','Traffic Signals',['Counts vehicles, then times','the green light to match.'],'Python','YOLOv8 OpenCV')]
    for k,(id,n,ds,l,tg) in enumerate(PR):
        def pr(t):
            o=[sq(26,28,18,t['hi']),tx(n,56,45,25,t['hi'],800)]
            for i,s in enumerate(ds):o.append(tx(s,27,88+i*28,21,t['fg']))
            o.append(sq(27,150,12,t['g'][3])+tx(l,47,163,18,t['fg'],800)+tx(tg,47+wid(l,18)+16,163,17,t['mu']))
            for i in range(27):o.append(sq(27+i*13.4,184,10,t['g'][random.choice([0,1,1,2,3])],f'class="tk" style="animation-delay:-{(27-i)*.12:.2f}s"'))
            return ''.join(o)
        card('p-'+id,210,f'{n}: {" ".join(ds)} {l}, {tg}',pr,'.tk{animation:tk 3.2s infinite}@keyframes tk{50%{opacity:.35}}',414)
    card('p-head',62,'Projects',lambda t:head(t,'projects','gh repo list').replace('y="26"','y="23"',1))
    # ---------------- links
    for id,n in(('email','Email'),('linkedin','LinkedIn'),('portfolio','Portfolio'),('techtraze','TechTraze'),('leetcode','LeetCode')):
        card('l-'+id,62,n,lambda t:sq(16,25,13,t['hi'],'class="b"')+tx(n,38,38,17.5,t['fg'],800),'.b{animation:b 2.4s infinite}@keyframes b{50%{opacity:.3}}',160)
    def push(t):
        o=[tx('$',29,46,22,t['hi'],800)+tx('git push origin main',54,46,22,t['fg'],800)+tx(f'Writing objects: 100% ({total}/{total}), done.',29,80,19,t['mu'])]
        for i in range(49):o.append(sq(29+i*16,98,13,t['e'])+sq(29+i*16,98,13,t['g'][3 if i<40 else 4 if t['gl'] else 2],f'class="pg" style="--d:{i/49*55:.1f};animation-delay:{i*.06:.2f}s"'))
        return ''.join(o)
    card('push',132,'git push origin main. Done.',push,'.pg{animation:pg 8s infinite}@keyframes pg{0%{opacity:0}2%,88%{opacity:1}94%,100%{opacity:0}}')


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    if len(sys.argv) > 1:   # draw from a saved file, for testing
        data = json.loads(pathlib.Path(sys.argv[1]).read_text())
    else:
        data = {'commits': latest_commits(), **calendar()}
    if not data['commits'] or not data['days']:
        sys.exit('GitHub returned no data, so the old pictures stay')
    draw(data)
