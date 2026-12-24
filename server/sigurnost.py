# Ukljuci js/sigurnost.js u aplikaciju. Sve ili nista; smije se pokretati vise puta.
import re,os,shutil,sys
A=(sys.argv[1] if len(sys.argv)>1 else '/opt/lekcija')+'/app/'
V='6'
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
if 'adminPotvrde' not in s:
    r("S.adminVideo($('#video'));","S.adminVideo($('#video')); S.adminPotvrde($('#potvrde'));",'potvrda 1')
    r('<div id="reports"></div>','<div id="potvrde"></div>\n    <div id="reports"></div>','potvrda 2')
    r('''<button data-ver="${t.id}" data-v="${!t.verified}">${t.verified ? 'Makni "Provjeren"' : 'Označi "Provjeren"'}</button>''','${S.unmark(t)}','potvrda 3')
    r('''${t.verified ? '<span class="badge" style="background:var(--success)">Provjeren</span>' : ''}''','${S.badge(t)}','potvrda 4')
    r('<br>${modeTags(t)}</span>','<br>${modeTags(t)}${S.mark(t)}</span>','potvrda 5')
    r("const score = t => Number(t.rating) * Math.log(t.review_count + 2);","const score = t => Number(t.rating) * Math.log(t.review_count + 2) + (t.verified ? 1 : 0);",'potvrda 6')
    r("'Spremi profil' : 'Pošalji profil na odobrenje'}</button></form>`;","'Spremi profil' : 'Pošalji profil na odobrenje'}</button></form><div id=\"pot\"></div>`;\n  if (t) S.potvrda($('#pot'), t);",'potvrda 7')
    r('<label class="lab">Obrazovanje<input class="inp" id="ed" maxlength="120" placeholder="npr. mag. matematike, 6 godina iskustva"','<label class="lab">Obrazovanje<input class="inp" id="ed" required minlength="5" maxlength="120" placeholder="npr. mag. matematike ili student 3. godine fizike"','potvrda 8')
    r('<label class="lab">O meni<textarea id="bio" maxlength="1000">','<label class="lab">O meni<textarea id="bio" required minlength="40" maxlength="1000" placeholder="Kako radiš, koliko iskustva imaš, za koga su tvoji satovi. Barem jedna ili dvije rečenice.">','potvrda 9')
    r("Učenici ga još ne vide.</div>' : ''} ${t ? `<div class=\"chips\">","Učenici ga još ne vide. Možeš odmah <a href=\"#/instruktor/profil\">potvrditi obrazovanje</a>.</div>' : ''}\n    ${t ? `<div class=\"chips\">",'potvrda 10')
    r("Lekcija satove ne snima.</p>","Lekcija satove ne snima.</p>\n<p>Instruktor koji želi oznaku o obrazovanju šalje sliku diplome ili potvrde o upisu. Vidi je samo administrator, briše se nakon odluke i ne ulazi u sigurnosne kopije.</p>",'potvrda 11')
    r("<p><b>Kako obrisati račun?</b>","<p><b>Što znači „Diploma provjerena” ili „Student, provjereno”?</b> Instruktor nam je poslao dokument i ime i obrazovanje se slažu s profilom. Oznaka nije jamstvo za kvalitetu sata, zato pogledaj i recenzije.</p>\n<p><b>Kako obrisati račun?</b>",'potvrda 12')
if 'mailBtn' not in s:
    r('${S.unmark(t)}','${S.unmark(t)}${S.mailBtn(t)}','mail 1')
    r("S.adminPotvrde($('#potvrde'));","S.adminPotvrde($('#potvrde')); S.adminMail();",'mail 2')
if 'class="tl"' not in s:
    # Okviri za prikaz u dva stupca na racunalu (css/ios.css)
    r("Učenici ga još ne vide.</div>' : ''} <div class=\"hero\">","Učenici ga još ne vide.</div>' : ''}\n    <div class=\"tl\"><div class=\"hero\">",'stupci 1')
    r('<h2 class="sec">Slobodni termini</h2>','</div><div class="tt"><h2 class="sec">Slobodni termini</h2>','stupci 2')
    r('<h2 class="sec">Recenzije (${revs.length})</h2>','</div><div class="tr"><h2 class="sec">Recenzije (${revs.length})</h2>','stupci 3')
    r('${S.tutorActions(t)} <div class="cbar">','${S.tutorActions(t)}</div>\n    <div class="cbar">','stupci 4')
if 'Odaberi grad' not in s:
    # Grad se bira odmah ispod imena i nije unaprijed odabran.
    r("levels: [], city: 'Sarajevo',","levels: [], city: '',",'grad 1')
    r('<label class="lab">Grad<select id="ct">${cityOpts(v.city)}</select></label>','','grad 2')
    r('<label class="lab">Obrazovanje<input class="inp" id="ed" required','<label class="lab">Grad u kojem držiš satove<select id="ct" required><option value="" ${v.city ? \'\' : \'selected\'} disabled>Odaberi grad</option>${cityOpts(v.city)}</select></label>\n    <label class="lab">Obrazovanje<input class="inp" id="ed" required','grad 3')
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
