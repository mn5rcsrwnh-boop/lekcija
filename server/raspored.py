# Raspored instruktora: tjedni termin ili samo jedan datum, bez duplih, rezervacija do 30 min prije. Smije se pokretati vise puta.
import re,os,shutil,sys
A=(sys.argv[1] if len(sys.argv)>1 else '/opt/lekcija')+'/app/js/app.js'
D=os.path.dirname(os.path.abspath(__file__))
n=open(D+'/raspored.js',encoding='utf-8').read()
slots,forma=n.split('/*---*/')
s=o=open(A,encoding='utf-8').read()
def zam(od,do,novo):
    global s
    if s.count(od)!=1 or s.count(do)!=1 or s.index(od)>s.index(do): raise SystemExit('raspored: nije nadjeno '+od)
    s=s[:s.index(od)]+novo.strip()+'\n\n'+s[s.index(do):]
zam('function buildSlots(avail, busy) {','async function tutorPage(id) {',slots)
zam('async function tutorAvailability(box','function tutorProfile(box, t) {',forma)
if s!=o:
    if not os.path.exists(A+'.prije-rasporeda'): shutil.copy2(A,A+'.prije-rasporeda')
    open(A+'.novo','w',encoding='utf-8').write(s); shutil.copymode(A,A+'.novo'); os.replace(A+'.novo',A)
print('RASPORED OK')
