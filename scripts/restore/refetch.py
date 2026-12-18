import json,re,sys,subprocess,os,time
S=sys.argv[1]; names=sys.argv[2:]
d=json.load(open(f'{S}/cdx_html.json'))[1:]
pages=json.load(open(f'{S}/archive/pages.json'))
for name in names:
  path='' if name=='index' else name
  cands=sorted([(t,o) for o,t,s,m,l in d if '?' not in o and re.sub(r'^https?://(www\.)?myhydropi\.com(:\d+)?','',o).strip('/')==path],reverse=True)
  done=False
  for t,o in cands[:8]:
    f=f'{S}/archive/html/{name}.html'
    r=subprocess.run(['curl','-sL','--max-time','90','-o',f,'-w','%{http_code}',f'https://web.archive.org/web/{t}id_/{o}'],capture_output=True,text=True)
    s=open(f,errors='ignore').read() if os.path.exists(f) else ''
    ok=r.stdout=='200' and '</html>' in s.lower()
    print(name,t,r.stdout,len(s),'OK' if ok else 'bad',flush=True)
    if ok: pages[name]={'ts':t,'url':o}; done=True; break
    time.sleep(2)
  if not done: print('FAILED',name)
json.dump(pages,open(f'{S}/archive/pages.json','w'),indent=1)
