import re,sys,shutil,os
B=sys.argv[1]
G={
'Škola':['Matematika','Fizika','Kemija','Biologija','Informatika','Geografija','Povijest','Priroda i društvo','Razredna nastava','Pomoć sa zadaćom'],
'Jezici':['Bosanski','Hrvatski','Srpski','Engleski','Njemački','Francuski','Talijanski','Španjolski','Turski','Ruski','Arapski','Latinski'],
'Društveni predmeti':['Filozofija','Logika','Psihologija','Sociologija'],
'Fakultet i struka':['Programiranje','Statistika','Ekonomija','Računovodstvo','Pravo','Anatomija','Elektrotehnika','Mehanika','Nacrtna geometrija'],
'Pripreme i vještine':['Priprema za maturu','Prijemni ispiti','Glazba','Likovna kultura'],
}
ALL=[s for l in G.values() for s in l]
from urllib.parse import quote
def rd(p): return open(p,encoding='utf-8').read()
def sub(pat,new,s,name):
    r,n=re.subn(pat,lambda m:new(m) if callable(new) else new,s,count=1,flags=re.S)
    if n!=1: sys.exit('STOP, nije nadjeno: '+name)
    return r
out={}
p=B+'/site/index.html'; s=rd(p)
if 'optgroup label="Škola"' not in s:
    opts='<option value="">Svi predmeti</option>'+''.join('<optgroup label="%s">%s</optgroup>'%(g,''.join('<option>%s</option>'%x for x in l)) for g,l in G.items())
    s=sub(r'<option>Matematika</option><option>Fizika</option><option>Engleski</option><option>Kemija</option>',opts,s,'popis na stranici')
    st='text-decoration: none; display: inline-flex; align-items: center; min-height: 44px; padding: 0 18px; border-radius: 999px; border: 1.5px solid #161A23; font-weight: 700'
    chips=''.join('<a href="https://app.lekcija.ba/#/?predmet=%s" style="%s">%s</a>\n'%(quote(x),st,x) for x in ALL)
    s=sub(r'(id="predmeti".*?gap: 12px">\n)(<a .*?</a>\n)+(?=</div>)',lambda m:m.group(1)+chips,s,'sekcija predmeti')
    s=sub(r"e\.preventDefault\(\);location\.href='https://app\.lekcija\.ba/';","e.preventDefault();var f=this.querySelectorAll('select'),q=[];if(f[0].value)q.push('predmet='+encodeURIComponent(f[0].value));if(f[1].value)q.push('grad='+encodeURIComponent(f[1].value));location.href='https://app.lekcija.ba/#/'+(q.length?'?'+q.join('&'):'');",s,'gumb Pronadji')
    out[p]=s
p=B+'/app/js/config.js'; s=rd(p)
if 'Razredna nastava' not in s:
    out[p]=sub(r'export const SUBJECTS = \[.*?\];','export const SUBJECTS = ['+', '.join("'%s'"%x for x in ALL)+'];',s,'popis u aplikaciji')
p=B+'/app/js/app.js'; s=rd(p)
if 'applyQuery' not in s:
    s=sub(r'let tutorsCache = null;',"let tutorsCache = null;\nfunction applyQuery(p) {\n  const s = p.get('predmet'), g = p.get('grad');\n  if (s && SUBJECTS.includes(s)) ui.sub = s;\n  if (g === 'Online') { ui.mode = 'o'; ui.city = 'Sve'; } else if (g && CITIES.includes(g)) ui.city = g;\n}",s,'app 1')
    s=sub(r'case undefined: return await home\(\);','case undefined: applyQuery(params); return await home();',s,'app 2')
    s=sub(r"drawList\(\);(\s*)\$\('#q'\)\.oninput",lambda m:"drawList();"+m.group(1)+"view.querySelector('.chips [aria-pressed=true]')?.scrollIntoView({ block: 'nearest', inline: 'center' });"+m.group(1)+"$('#q').oninput",s,'app 3')
    out[p]=s
p=B+'/app/sw.js'; s=rd(p)
if 'lekcija-v3' not in s: out[p]=sub(r'lekcija-v\d+','lekcija-v3',s,'sw')
# upisi tek kad su sve izmjene uspjele
for p,s in out.items():
    if not os.path.exists(p+'.prije'): shutil.copy2(p,p+'.prije')
    open(p,'w',encoding='utf-8').write(s)
print('PREDMETI OK (%d)'%len(ALL))
