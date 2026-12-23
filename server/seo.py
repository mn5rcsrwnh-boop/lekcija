# Pocetna stranica: canonical, slika za dijeljenje, podaci o organizaciji i linkovi na stranice predmeta.
import re,json,shutil,os,sys
p=(sys.argv[1] if len(sys.argv)>1 else '/opt/lekcija')+'/site/index.html'; s=o=open(p,encoding='utf-8').read()
U='https://lekcija.ba/'
if 'rel="canonical"' not in s:
    ld={'@context':'https://schema.org','@graph':[{'@type':'Organization','@id':U+'#org','name':'Lekcija','url':U,'logo':U+'img/icon.png','email':'podrska@lekcija.ba'},{'@type':'WebSite','name':'Lekcija','alternateName':'lekcija.ba','url':U,'inLanguage':'hr','publisher':{'@id':U+'#org'}}]}
    if s.count('</head>')!=1: raise SystemExit('seo: head')
    s=re.sub(r'<title>.*?</title>','<title>Lekcija – instrukcije uživo i online u BiH i regiji</title>',s,count=1,flags=re.S)
    s=re.sub(r'<meta property="og:image"[^>]*>','<meta property="og:image" content="%simg/podijeli.png">'%U,s)
    s=s.replace('</head>','<link rel="canonical" href="%s">\n<meta property="og:url" content="%s">\n<meta property="og:type" content="website">\n<meta name="twitter:card" content="summary_large_image">\n<script type="application/ld+json">%s</script>\n</head>'%(U,U,json.dumps(ld,ensure_ascii=False)))
for q,k in (('Matematika','matematika'),('Fizika','fizika'),('Kemija','kemija'),('Engleski','engleski'),('Njema%C4%8Dki','njemacki'),('Programiranje','programiranje'),('Priprema%20za%20maturu','priprema-za-maturu'),('Razredna%20nastava','razredna-nastava')):
    s=s.replace('href="https://app.lekcija.ba/#/?predmet=%s"'%q,'href="/%s/"'%k)
if 'href="/za-instruktore/"' not in s:
    i=s.rfind('href="#instruktori"')
    if i>0: s=s[:i]+'href="/za-instruktore/"'+s[i+len('href="#instruktori"'):]
if s!=o:
    if not os.path.exists(p+'.prije-seo'): shutil.copy2(p,p+'.prije-seo')
    open(p+'.novo','w',encoding='utf-8').write(s); shutil.copymode(p,p+'.novo'); os.replace(p+'.novo',p)
print('SEO OK')
