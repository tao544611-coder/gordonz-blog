import os, re, html, glob, datetime
BASE=os.path.dirname(os.path.abspath(__file__))
SITE=os.path.join(BASE,'site'); os.makedirs(SITE,exist_ok=True)
def parse(p):
    t=open(p,encoding='utf-8').read()
    m=re.match(r'---\n(.*?)\n---\n(.*)',t,re.S)
    meta,body=(m.group(1),m.group(2)) if m else ('',t)
    d={}
    for line in meta.splitlines():
        if ':' in line:
            k,v=line.split(':',1); d[k.strip()]=v.strip()
    slug=os.path.splitext(os.path.basename(p))[0]
    return d,body,slug
def md2html(md):
    out=[]
    for block in re.split(r'\n\s*\n',md.strip()):
        b=block.strip()
        if not b: continue
        img=re.match(r'!\[(.*?)\]\((.*?)\)',b)
        if img: out.append(f'<figure><img src="{img.group(2)}" alt="{html.escape(img.group(1))}"></figure>'); continue
        if b.startswith('## '): out.append(f'<h2>{html.escape(b[3:])}</h2>'); continue
        if b.startswith('# '): out.append(f'<h1>{html.escape(b[2:])}</h1>'); continue
        if all(l.startswith('- ') for l in b.splitlines()):
            out.append('<ul>'+''.join(f'<li>{html.escape(l[2:])}</li>' for l in b.splitlines())+'</ul>'); continue
        txt=html.escape(b).replace('\n','<br>')
        txt=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',txt)
        txt=re.sub(r'\[(.+?)\]\((.+?)\)',r'<a href="\2">\1</a>',txt)
        out.append(f'<p>{txt}</p>')
    return '\n'.join(out)
CSS='''*{box-sizing:border-box}
:root{--bg:#f7f5f0;--card:#fff;--text:#1c1a17;--muted:#8a8578;--accent:#c2410c;--border:#e8e2d6}
@media(prefers-color-scheme:dark){:root{--bg:#141210;--card:#1e1b17;--text:#ece7dd;--muted:#9a9484;--accent:#fb923c;--border:#33302a}}
body{margin:0;font-family:Georgia,"Songti SC","SimSun",serif;background:var(--bg);color:var(--text);line-height:1.9}
.hero{max-width:820px;margin:0 auto;padding:72px 24px 24px;text-align:center}
.hero .avatar{width:84px;height:84px;border-radius:50%;margin:0 auto 18px;background:linear-gradient(135deg,#c2410c,#ea580c);color:#fff;font-size:36px;line-height:84px;font-family:Georgia,serif}
.hero h1{font-size:42px;margin:0;letter-spacing:1px}
.hero .tagline{color:var(--muted);margin:8px 0 0;font-size:16px}
.hero .rule{width:48px;height:3px;background:var(--accent);margin:26px auto 0;border-radius:2px}
main{max-width:820px;margin:0 auto;padding:28px 24px 40px}
.card{background:var(--card);border:1px solid var(--border);border-radius:16px;padding:32px 36px;margin-bottom:22px;transition:transform .15s,box-shadow .15s}
.card:hover{transform:translateY(-2px);box-shadow:0 10px 30px rgba(0,0,0,.08)}
.card h2{margin:0 0 8px;font-size:24px;line-height:1.4}
.card h2 a{color:var(--text);text-decoration:none}
.card h2 a:hover{color:var(--accent)}
.meta{color:var(--muted);font-size:14px;font-family:-apple-system,"PingFang SC",sans-serif}
.excerpt{color:var(--muted);margin:10px 0 0}
article.post{background:var(--card);border:1px solid var(--border);border-radius:16px;padding:40px 44px}
article.post h2{font-size:30px;line-height:1.4;margin:0 0 10px}
article.post p{font-size:17px}
img{max-width:100%;border-radius:10px}
a{color:var(--accent)}
.back{font-family:-apple-system,"PingFang SC",sans-serif;font-size:14px;text-decoration:none}
footer{max-width:820px;margin:0 auto;padding:10px 24px 48px;color:var(--muted);font-size:14px;text-align:center;font-family:-apple-system,"PingFang SC",sans-serif}
@media(max-width:640px){.hero{padding-top:48px}.hero h1{font-size:34px}.card{padding:24px}article.post{padding:28px 24px}}'''
def page(title,body):
    return f'<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><style>{CSS}</style></head><body><div class="hero"><div class="avatar">G</div><h1>GordonZ</h1><p class="tagline">跨境电商 · AI · 生活</p><div class="rule"></div></div><main>{body}</main><footer>© {datetime.date.today().year} GordonZ · Powered by Cloudflare Pages</footer></body></html>'
posts=[]
for p in sorted(glob.glob(os.path.join(BASE,'posts','*.md')),reverse=True):
    d,body,slug=parse(p); posts.append((d,body,slug))
    os.makedirs(os.path.join(SITE,slug),exist_ok=True)
    open(os.path.join(SITE,slug,'index.html'),'w',encoding='utf-8').write(page(d.get('title',slug),f'<p><a class="back" href="/">← 返回首页</a></p><article class="post"><h2>{html.escape(d.get("title",""))}</h2><div class="meta">{d.get("date","")}</div>{md2html(body)}</article>'))
items=''.join(f'<div class="card"><h2><a href="/{slug}/">{html.escape(d.get("title",slug))}</a></h2><div class="meta">{d.get("date","")}</div><p class="excerpt">{html.escape(body.strip().splitlines()[0][:120])}</p></div>' for d,body,slug in posts)
open(os.path.join(SITE,'index.html'),'w',encoding='utf-8').write(page('GordonZ',items or '<p>暂无文章</p>'))
print('built',len(posts),'posts')
import shutil
admin_src=os.path.join(BASE,'admin','index.html')
if os.path.exists(admin_src):
    os.makedirs(os.path.join(SITE,'admin'),exist_ok=True)
    shutil.copy(admin_src,os.path.join(SITE,'admin','index.html'))
