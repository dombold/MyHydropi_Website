import json,re,sys,subprocess,os,time
S=sys.argv[1]
d=json.load(open(f'{S}/cdx_html.json'))[1:]
best={}
for o,t,s,m,l in d:
  p=re.sub(r'^https?://(www\.)?myhydropi\.com(:\d+)?','',o).split('?')[0].rstrip('/') or '/'
  if re.search(r'wp-|feed|/amp$|/page/|/tag/|/category/|/author/|comment|/20\d\d|cdn-cgi|\.(php|xml|txt)',p): continue
  best.setdefault(p,[]).append((t,o))
out={}
for p,v in sorted(best.items()):
  v.sort(reverse=True)
  name=(p.strip('/') or 'index')
  for t,o in v[:4]:
    f=f'{S}/archive/html/{name}.html'
    r=subprocess.run(['curl','-sL','--max-time','90','-o',f,'-w','%{http_code}',f'https://web.archive.org/web/{t}id_/{o}'],capture_output=True,text=True)
    ok=r.stdout=='200' and os.path.getsize(f)>5000 and 'entry-content' in open(f,errors='ignore').read()+('entry-content' if name in('index',) else '')
    print(name,t,r.stdout,os.path.getsize(f) if os.path.exists(f) else 0,'OK' if ok else 'retry',flush=True)
    if ok: out[name]={'ts':t,'url':o}; break
    time.sleep(2)
  time.sleep(1)
json.dump(out,open(f'{S}/archive/pages.json','w'),indent=1)
print('saved',len(out),'of',len(best))
