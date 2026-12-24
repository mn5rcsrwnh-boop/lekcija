# Oznaka verzije na datotekama aplikacije, da nitko ne ostane na staroj. Povecaj V kad se mijenja app/js ili app/css.
import re
V='16'; A='/opt/lekcija/app/'
def ed(f,pairs):
    s=open(A+f,encoding='utf-8').read(); o=s
    for p,r in pairs:
        s,n=re.subn(p,r,s)
        if not n: raise SystemExit('verzija: nije nadjeno '+p)
    if s!=o: open(A+f,'w',encoding='utf-8').write(s)
ed('index.html',[(r'js/app\.js(\?v=\w+)?(?=["\'])','js/app.js?v='+V)])
ed('js/app.js',[(r"'\./config\.js(\?v=\w+)?'","'./config.js?v="+V+"'")])
ed('sw.js',[(r"lekcija-v\d+",'lekcija-v'+V),(r"fetch\(e\.request(, \{ cache: 'no-cache' \})?\)","fetch(e.request, { cache: 'no-cache' })")])
print('VERZIJA OK '+V)
