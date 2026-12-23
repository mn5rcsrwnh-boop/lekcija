# Ukljuci js/sigurnost.js u aplikaciju. Sve ili nista; smije se pokretati vise puta.
import re,os,shutil,sys
A=(sys.argv[1] if len(sys.argv)>1 else '/opt/lekcija')+'/app/'
V='3'
s=o=open(A+'js/app.js',encoding='utf-8').read()
def r(old,new,ime):
    global s
    p=r'\s+'.join(re.escape(x) for x in old.split())
    s,n=re.subn(p,lambda m:new,s)
    if n!=1: raise SystemExit('sigurnost: %s nadjeno %d puta'%(ime,n))
if not os.path.exists(A+'js/sigurnost.js'): raise SystemExit('sigurnost: nema js/sigurnost.js')
if 'createSafety' not in s:
    r("const isTutor = () => me.profile?.role === 'tutor';","const isTutor = () => me.profile?.role === 'tutor';\nimport { createSafety } from './sigurnost.js?v=1';\nconst S = createSafety({ sb, q, esc, toast, me, view, needLogin, refresh: () => route() });",'uvoz')
    r("$('#who').textContent = me.profile","await S.load();\n  $('#who').textContent = me.profile",'loadMe')
    r("let L = tutorsCache.filter(t =>","let L = tutorsCache.filter(t => !S.blocked.has(t.id) &&",'popis')
    r("const busy = new Set(","S.dropBlocked(revs, 'student_id');\n  const busy = new Set(",'recenzije')
    r("${new Date(r.created_at).toLocaleDateString('hr')} · potvrđen sat</div>","${new Date(r.created_at).toLocaleDateString('hr')} · potvrđen sat</div>${S.reviewActions(r)}",'prijava recenzije')
    r('<div class="cbar"><button class="go" id="book"','${S.tutorActions(t)}\n    <div class="cbar"><button class="go" id="book"','profil')
    r("Sat je održan</button>` : ''} </div></div>`;","Sat je održan</button>` : ''}\n    </div>${S.studentActions(b)}</div>`;",'ucenik')
    r('<button class="gh" id="out">','${S.blockedList()}\n    <button class="gh" id="out">','racun')
    r('<h2 class="sec">Instruktori</h2> ${tutors.map(','<div id="reports"></div>\n    <h2 class="sec">Instruktori</h2>\n    ${tutors.map(','admin 1')
    r("$$('[data-ap]').forEach(","S.adminReports($('#reports'));\n  $$('[data-ap]').forEach(",'admin 2')
    r("""view.innerHTML = '<h1 class="hello">Provjeri email</h1><p>Poslali smo ti link za prijavu. Otvori ga na ovom uređaju i vratit ćeš se ovdje prijavljen.</p>';""","S.codePage($('#em').value.trim());",'kod')
    r("Bez lozinke: na email ti stiže link za prijavu. Otvori ga na ovom uređaju.","Bez lozinke: na email ti stiže kod za prijavu.",'tekst')
    r("Pošalji link za prijavu","Pošalji kod za prijavu",'gumb')
    r("sb.auth.onAuthStateChange(async (event) => {","(f => sb.auth.onAuthStateChange(e => { setTimeout(() => f(e), 0); }))(async (event) => {",'auth')
    r("mimo pravila platforme radi izbjegavanja provizije.</p>","mimo pravila platforme radi izbjegavanja provizije.</p>\n<p>Uvrede, prijetnje i neprimjeren sadržaj ne toleriramo. Svaki profil i recenziju možeš prijaviti, a svaku osobu blokirati. Prijave pregledavamo u roku od 24 sata, uklanjamo sporan sadržaj i isključujemo korisnike koji krše pravila.</p>",'uvjeti')
    r("<p><b>Kako obrisati račun?</b>","<p><b>Kako prijaviti ili blokirati nekoga?</b> Na profilu instruktora, uz recenziju ili uz rezervaciju odaberi Prijavi ili Blokiraj.</p>\n<p><b>Kako obrisati račun?</b>",'podrska')
if 'admin_stats' not in s:
    r("q(sb.from('bookings').select('id', { count: 'exact', head: true }))","q(sb.rpc('admin_stats'))",'brojke 1')
    r("<b>${nBook}</b>","<b>${nBook.bookings}</b>",'brojke 2')
    r('<div id="reports"></div>','''<h2 class="sec">Učenici</h2>
    <div class="facts"><div><b>${nBook.students}</b><small>ukupno</small></div><div><b>${nBook.week}</b><small>novih u 7 dana</small></div><div><b>${nBook.active}</b><small>s rezervacijom</small></div></div>
    <p class="sb">Imena i emailovi učenika ovdje se namjerno ne prikazuju.</p>
    <div id="reports"></div>''','brojke 3')
    r("obavijesti o terminima i sprječavanje zlouporabe.</p>","obavijesti o terminima i sprječavanje zlouporabe.</p>\n<p>Ime učenika vidi samo instruktor kod kojeg je rezervirao sat. U administraciji platforme prikazujemo samo ukupan broj učenika, bez imena i emailova. Iznimka je prijava zlouporabe, koja sadrži ime prijavljene osobe. Samoj bazi pristupamo samo radi održavanja, sigurnosti ili zakonske obveze.</p>",'privatnost')
if 'adminVideo' not in s:
    r("S.adminReports($('#reports'));","S.adminReports($('#reports')); S.adminVideo($('#video'));",'video 1')
    r('<div id="reports"></div>','<div id="reports"></div>\n    <div id="video"></div>','video 2')
    r("Uđi u online učionicu</a>` : ''}","Uđi u online učionicu</a>${S.roomHint(b)}` : ''}",'video 3')
    r("Uđi u učionicu</a>` : ''}","Uđi u učionicu</a>${S.roomHint(b)}` : ''}",'video 4')
    r("Emailovi za prijavu šalju se preko pružatelja usluge e-pošte.</p>","Emailovi za prijavu šalju se preko pružatelja usluge e-pošte. Online sat odvija se preko vanjske usluge za video pozive. Lekcija satove ne snima.</p>",'video 5')
if 'rejectBtn' not in s:
    r("${t.approved ? 'Ukloni s popisa' : 'Odobri'}</button>","${t.approved ? 'Ukloni s popisa' : 'Odobri'}</button>${S.rejectBtn(t)}",'odbij')
s=re.sub(r"\./sigurnost\.js\?v=\w+","./sigurnost.js?v="+V,s)
w=x=open(A+'sw.js',encoding='utf-8').read()
if 'js/sigurnost.js' not in w:
    w,n=re.subn(r"'js/app\.js',",lambda m:"'js/app.js', 'js/sigurnost.js',",w)
    if n!=1: raise SystemExit('sigurnost: sw')
for f,n,b in (('js/app.js',s,o),('sw.js',w,x)):
    if n==b: continue
    if not os.path.exists(A+f+'.prije-sigurnosti'): shutil.copy2(A+f,A+f+'.prije-sigurnosti')
    open(A+f+'.novo','w',encoding='utf-8').write(n); shutil.copymode(A+f,A+f+'.novo'); os.replace(A+f+'.novo',A+f)
print('SIGURNOST OK '+V)
