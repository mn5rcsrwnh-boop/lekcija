# Link za instruktore: app.lekcija.ba/#/prijava?uloga=instruktor odmah odabire "Instruktor".
def rd(p): return open(p,encoding='utf-8').read()
def wr(p,s): open(p,'w',encoding='utf-8').write(s)
p='/opt/lekcija/app/js/app.js'; s=rd(p)
if 'uloga' not in s:
    for a,b in [("case 'prijava': return loginPage();","case 'prijava': return loginPage(params);"),
                ("function loginPage() {","function loginPage(params) {"),
                ("$('#f').onsubmit = async e => { e.preventDefault(); $('#ok').disabled = true; const { error }",None)]:
        if b is None: continue
        if s.count(a)!=1: raise SystemExit('STOP: '+a)
        s=s.replace(a,b)
    i=s.index('function loginPage(params)'); j=s.index("$('#f').onsubmit",i)
    s=s[:j]+"if (params?.get('uloga') === 'instruktor') view.querySelector('[name=role][value=tutor]').checked = true;\n  "+s[j:]
    wr(p,s)
p='/opt/lekcija/site/index.html'; s=rd(p)
wr(p,s.replace('https://app.lekcija.ba/#/prijava"','https://app.lekcija.ba/#/prijava?uloga=instruktor"'))
print('INSTRUKTOR LINK OK')
