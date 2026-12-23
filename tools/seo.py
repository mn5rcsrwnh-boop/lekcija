# Slaze stranice predmeta, stranicu za instruktore, robots.txt i sitemap.xml u site/.
import json,os,html
from urllib.parse import quote
D='2026-12-23'; U='https://lekcija.ba/'; APP='https://app.lekcija.ba/#/'
# adresa: (predmet u aplikaciji, naslov, opis, uvod, [(naslov, tekst)], [(pitanje, odgovor)])
P={
'matematika':('Matematika','Instrukcije iz matematike','Instrukcije iz matematike za osnovnu, srednju i fakultet, uživo ili online. Cijenu i termin vidiš prije rezervacije.',
 'Matematika se gradi stepenicu po stepenicu. Kad jedna nedostaje, sve iza nje izgleda teže nego što jest. Dobar instruktor prvo nađe tu stepenicu.',
 [('Osnovna škola','Razlomci, postoci, jednadžbe, geometrija i zadaci s riječima. Najčešće zapne kod razlomaka u petom i šestom razredu, a to se kasnije osjeti u svemu.'),
  ('Srednja škola','Funkcije, trigonometrija, logaritmi, nizovi, derivacije i integrali. Prije testa se isplati proći zadatke iz bilježnice, a ne samo iz zbirke.'),
  ('Fakultet','Matematika 1 i 2, linearna algebra, statistika. Instruktoru pošalji prošle rokove, jer se na njima najbrže vidi što treba vježbati.')],
 [('Koliko sati treba prije testa?','Za jednu cjelinu često su dovoljna dva do tri sata, ako se između vježba. Za rupe iz prošlih razreda treba redovit rad, npr. jednom tjedno.'),
  ('Može li matematika online?','Može. Zadaci se rješavaju na zajedničkom ekranu ili se bilježnica slika mobitelom.')]),
'fizika':('Fizika','Instrukcije iz fizike','Instrukcije iz fizike za osnovnu i srednju školu te fakultet, uživo ili online. Od Newtonovih zakona do elektriciteta.',
 'U fizici se rijetko zapne na formuli. Češće na tome što zadatak zapravo opisuje. Zato se na satu prvo crta, pa tek onda računa.',
 [('Osnovna škola','Mjerne jedinice, gustoća, sila, tlak, rad i energija. Pretvaranje jedinica je najčešći uzrok krivog rezultata.'),
  ('Srednja škola','Kinematika, dinamika, termodinamika, elektricitet i optika. Dobro je znati i nešto trigonometrije, pa instruktor često radi oboje.'),
  ('Fakultet','Fizika 1 i 2 na tehničkim studijima, gdje se traži i račun s derivacijama i integralima.')],
 [('Je li problem fizika ili matematika?','Često oboje. Instruktor to vidi na prvom satu, po tome gdje se zadatak zaustavi.'),
  ('Što donijeti na prvi sat?','Bilježnicu, zadnji test i popis gradiva za idući.')]),
'kemija':('Kemija','Instrukcije iz kemije (hemije)','Instrukcije iz kemije (hemije) za osnovnu i srednju školu te prijemni za medicinu i farmaciju, uživo ili online.',
 'Kemija, ili hemija, ima svoj jezik. Kad se nauče formule i izjednačavanje jednadžbi, ostatak gradiva postane puno čitljiviji.',
 [('Osnovna škola','Građa atoma, periodni sustav, kemijske veze i prve jednadžbe reakcija.'),
  ('Srednja škola','Mol i stehiometrija, otopine, kiseline i baze, redoks i organska kemija. Stehiometrija je mjesto gdje najviše učenika zapne.'),
  ('Prijemni za medicinu i farmaciju','Vježba se na testovima iz prošlih godina s fakulteta na koji se upisuješ, jer se testovi razlikuju.')],
 [('Kad krenuti s pripremom za prijemni?','Što ranije, to mirnije. Nekoliko mjeseci prije ispita ostavlja vremena za cijelo gradivo i ponavljanje.'),
  ('Radi li se i biologija?','Neki instruktori predaju oboje. To piše na profilu.')]),
'engleski':('Engleski','Instrukcije iz engleskog','Instrukcije iz engleskog jezika za djecu, školu, maturu i odrasle. Konverzacija i gramatika, uživo ili online.',
 'Engleski se nauči govoreći. Sat s jednom osobom daje više govora nego tjedan u razredu, a pogreške se isprave odmah.',
 [('Djeca i osnovna škola','Čitanje, osnovna vremena i priprema za test. Kod mlađih su kraći sati i igra korisniji od popisa riječi.'),
  ('Srednja škola i matura','Eseji, gramatika i čitanje s razumijevanjem.'),
  ('Odrasli','Konverzacija, engleski za posao i priprema za razgovor za posao.')],
 [('Je li online jednako dobro?','Za jezike je online vrlo prirodan, jer je naglasak na razgovoru. I izbor instruktora je veći.'),
  ('Kako znati svoju razinu?','Instruktor je procijeni na prvom satu kroz razgovor i nekoliko zadataka.')]),
'njemacki':('Njemački','Instrukcije iz njemačkog','Instrukcije iz njemačkog jezika za školu, posao i ispite A1, A2 i B1. Uživo ili online, s jasnom cijenom po satu.',
 'Njemački mnogi u BiH uče s konkretnim planom: škola, posao ili preseljenje. Cilj određuje i način rada, zato ga reci odmah na početku.',
 [('Škola','Članovi, padeži, glagoli i red riječi. Padeži se najbrže nauče na cijelim rečenicama.'),
  ('Ispiti A1, A2, B1','Vježba se točno ono što ispit traži: slušanje, čitanje, pisanje i govor. Prijavu i termine provjeri kod ustanove koja ispit održava.'),
  ('Posao u inozemstvu','Rječnik struke i razgovor za posao, npr. za zdravstvo, građevinu ili ugostiteljstvo.')],
 [('Koliko treba od nule do A1?','Ovisi o tempu. Uz redovite sate i svakodnevnu vježbu obično se računa u mjesecima, ne tjednima.'),
  ('Izdaje li Lekcija certifikat?','Ne. Lekcija te povezuje s instruktorom, a certifikat izdaje ustanova kod koje polažeš ispit.')]),
'programiranje':('Programiranje','Instrukcije iz programiranja i informatike','Instrukcije iz programiranja i informatike: C, C++, Python, Java i baze podataka, za školu i fakultet, najčešće online.',
 'Programiranje se ne uči čitanjem tuđeg koda. Na dobrom satu tipkaš ti, a instruktor pita zašto baš tako.',
 [('Škola','Algoritmi, petlje i grananja, osnove Pythona ili C++ te informatika za školu.'),
  ('Fakultet','Strukture podataka, objektno programiranje i baze podataka. Pokaži zadatke s vježbi, jer se način rada razlikuje od fakulteta do fakulteta.'),
  ('Početak karijere','Prvi projekt i priprema za razgovor za posao.')],
 [('Treba li mi jako računalo?','Ne. Za početak je dovoljan svaki noviji laptop s internetom.'),
  ('Hoće li instruktor napisati moj zadatak?','Ne. Pomoći će ti da ga razumiješ i riješiš sam, jer ga na ispitu trebaš braniti.')]),
'priprema-za-maturu':('Priprema za maturu','Priprema za maturu','Priprema za eksternu i državnu maturu uz instruktora: matematika, jezici i ostali predmeti, uživo ili online.',
 'Za maturu ne treba učiti sve odjednom. Treba znati što ispit traži i gdje gubiš bodove, pa od toga složiti plan.',
 [('Prvi korak','Riješi jedan prošli ispit na vrijeme, bez pomoći. Rezultat pokazuje odakle krenuti.'),
  ('Plan','Teme poredaj po tome koliko bodova nose i koliko ti idu. Na početak stavi one koje donose najviše, a najslabije su.'),
  ('Zadnja dva tjedna','Samo cijeli ispiti na vrijeme i ponavljanje pogrešaka. Novo gradivo tada više smeta nego što pomaže.')],
 [('Je li matura svugdje ista?','Nije. U BiH pravila ovise o kantonu i entitetu, a u Hrvatskoj postoji državna matura. Pravila i termine provjeri kod svoje škole.'),
  ('Kad početi?','Jedan sat tjedno od jeseni lakši je od svakodnevnog učenja u svibnju.')]),
'razredna-nastava':('Razredna nastava','Instrukcije za niže razrede','Pomoć sa zadaćom i instrukcije za učenike od prvog do petog razreda: čitanje, pisanje, računanje i navike učenja.',
 'Kod mlađe djece cilj nije još jedan sat škole. Cilj je da dijete ponovno pomisli: ovo ja mogu.',
 [('Čitanje i pisanje','Kratko, ali često. Deset minuta dnevno vrijedi više od sat vremena nedjeljom.'),
  ('Računanje','Tablica množenja, zbrajanje i oduzimanje do tisuću i prvi zadaci s riječima.'),
  ('Navike','Kako se rasporedi zadaća, što prvo i kad je pauza. To ostaje i za više razrede.')],
 [('Može li roditelj biti prisutan?','Naravno. Dogovori to s instruktorom prije prvog sata.'),
  ('Uživo ili online?','Za najmlađe je obično bolje uživo. Od četvrtog ili petog razreda online može raditi jednako dobro.')]),
}
e=html.escape
CSS='''*{box-sizing:border-box}body{margin:0;background:#F6F2EC;color:#161A23;font:17px/1.6 "DM Sans",system-ui,sans-serif}a{color:#B8361A}
.w{max-width:960px;margin:0 auto;padding:0 20px}header .w{display:flex;justify-content:space-between;align-items:center;min-height:68px}
.logo{font-size:25px;font-weight:700;letter-spacing:-.04em;color:#161A23;text-decoration:none}.logo i{color:#F0532D;font-style:normal}
.b{display:inline-grid;place-items:center;min-height:50px;padding:0 24px;border-radius:999px;background:#161A23;color:#fff;font-weight:700;text-decoration:none}
.hero{background:#F0532D;border-radius:28px;padding:44px 32px;margin:8px 0 48px}.hero p{font-size:19px;max-width:38em;margin:16px 0 24px}
h1,h2,h3{letter-spacing:-.025em;line-height:1.12;margin:0;text-wrap:balance}h1{font-size:clamp(34px,6vw,54px)}h2{font-size:30px;margin:0 0 20px}h3{font-size:20px;margin:0 0 8px}
.g{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:14px;margin-bottom:48px}.g div,details{background:#fff;border-radius:22px;padding:22px}.g p{margin:0}
details{margin-bottom:10px}summary{font-weight:700;cursor:pointer}details p{margin:10px 0 0}.box{background:#161A23;color:#fff;border-radius:28px;padding:32px;margin:0 0 48px}.box a:not(.b){color:#FF8F73}.box .b{background:#F0532D;color:#161A23}.box p{margin:12px 0 20px}
.l{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 48px}.l a{min-height:44px;display:inline-grid;place-items:center;padding:0 18px;border:1.5px solid #161A23;border-radius:999px;color:#161A23;font-weight:700;text-decoration:none}
nav.p{font-size:15px;margin:8px 0}footer{padding:0 0 40px;font-size:15px;color:#5A5F6B}:focus-visible{outline:3px solid #3550E8;outline-offset:2px}'''
def page(slug,title,desc,h1,intro,cta,href,mid,crumb,kraj=True):
    url=U+slug+'/'
    ld={'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Lekcija','item':U},{'@type':'ListItem','position':2,'name':crumb,'item':url}]}
    links=''.join('<a href="/%s/">%s</a>'%(k,e(v[0])) for k,v in P.items() if k!=slug)
    os.makedirs('site/'+slug,exist_ok=True)
    open('site/%s/index.html'%slug,'w').write(f'''<!doctype html>
<html lang="hr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:url" content="{url}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{U}img/{'podijeli-instruktori' if slug=='za-instruktore' else 'podijeli'}.png">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#F6F2EC"><link rel="icon" href="/img/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/img/icon.png">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,700&display=swap" rel="stylesheet">
<style>{CSS}</style><script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script></head><body>
<header><div class="w"><a class="logo" href="/" aria-label="Lekcija, početna">lekcija<i>.</i></a><a class="b" href="{APP}">Pronađi</a></div></header>
<main class="w"><nav class="p" aria-label="Putanja"><a href="/">Početna</a> / {e(crumb)}</nav>
<section class="hero"><h1>{e(h1)}</h1><p>{e(intro)}</p><a class="b" href="{href}">{e(cta)}</a></section>
{mid}{'<h2>Ostali predmeti</h2><div class="l">'+links+'</div>' if kraj else ''}</main>
<footer><div class="w">© 2026 Lekcija · <a href="{APP}uvjeti">Uvjeti korištenja</a> · <a href="{APP}privatnost">Privatnost</a> · <a href="mailto:podrska@lekcija.ba">podrska@lekcija.ba</a></div></footer></body></html>
''')
cards=lambda l:'<div class="g">'+''.join('<div><h3>%s</h3><p>%s</p></div>'%(e(a),e(b)) for a,b in l)+'</div>'
faq=lambda l:'<h2>Česta pitanja</h2>'+''.join('<details><summary>%s</summary><p>%s</p></details>'%(e(a),e(b)) for a,b in l)+'<div style="height:38px"></div>'
CIJ=('Koliko košta sat?','Cijenu određuje instruktor i vidiš je prije rezervacije. Preporučeni raspon na Lekciji je 15 do 30 KM uživo i 12 do 25 KM online za 45 minuta.')
for k,(s,h,d,intro,c,f) in P.items():
    mid='<h2>Što se radi na satu</h2>'+cards(c)+faq([CIJ]+f)+f'<section class="box"><h2>Predaješ ovaj predmet?</h2><p>Lekcija tek kreće i traži prve instruktore. Cijenu i termine određuješ sam.</p><a class="b" href="/za-instruktore/">Postani instruktor</a></section>'
    page(k,h+' – uživo i online | Lekcija',d,h,intro,'Pogledaj instruktore',APP+'?predmet='+quote(s),mid,s)
page('za-instruktore','Postani instruktor – drži instrukcije uživo ili online | Lekcija','Držiš instrukcije ili želiš početi? Otvori profil na Lekciji: sam određuješ cijenu, termine i radiš li uživo ili online.','Drži instrukcije na svoj način',
 'Otvori profil, upiši slobodne termine i cijenu. Učenik rezervira, ti potvrdiš. Tijekom probnog razdoblja ništa se ne naplaćuje.','Otvori profil',APP+'prijava?uloga=instruktor',
 '<h2>Kako početi</h2>'+cards([('1. Profil','Predmeti, razine, grad i nekoliko rečenica o tome kako radiš.'),('2. Raspored','Kad si slobodan svaki tjedan. Aplikacija od toga sama složi termine od 45 minuta.'),('3. Odobrenje','Svaki profil pregledamo prije objave. Zatim te učenici mogu pronaći i rezervirati.')])
 +faq([('Koliko Lekcija uzima?','Tijekom probnog razdoblja ništa. Kasnije je osnovni profil bez članarine, uz 12% provizije na održane satove. Plus (19 KM mjesečno) ima 8%, a Pro (39 KM mjesečno) 5%.'),
       ('Kako odrediti cijenu?','Sam je biraš. Za orijentaciju: 15 do 30 KM uživo i 12 do 25 KM online za 45 minuta.'),
       ('Moram li biti profesor?','Ne. Studenti su dobrodošli ako dobro znaju predmet. U profilu iskreno napiši obrazovanje i iskustvo.'),
       ('Što je s porezom?','Prihod od instrukcija može biti oporeziv. Kako ga prijaviti ovisi o tome gdje živiš, pa pitaj poreznu upravu ili knjigovođu.')]),'Za instruktore')
# Google Play trazi javnu stranicu za brisanje racuna.
page('brisanje-racuna','Brisanje računa | Lekcija','Kako obrisati račun i podatke u aplikaciji Lekcija, u aplikaciji ili emailom.','Brisanje računa u aplikaciji Lekcija',
 'Račun možeš obrisati sam, odmah. Ako više nemaš aplikaciju, pošalji nam email.','Pošalji zahtjev emailom','mailto:podrska@lekcija.ba?subject=Brisanje%20ra%C4%8Duna%20Lekcija',
 '<h2>Kako</h2>'+cards([('U aplikaciji ili na webu','Prijavi se, otvori Račun, pa Obriši račun. Za potvrdu upiši OBRIŠI. Račun se briše odmah.'),('Emailom','Piši na podrska@lekcija.ba s adrese kojom se prijavljuješ i navedi da želiš obrisati račun. Tako znamo da je račun tvoj.')])
 +'<h2>Što se briše</h2>'+cards([('Odmah','Email i ime, instruktorski profil, termini, napomene uz sat i recenzije.'),('Nakon najviše 7 dana','Podaci u sigurnosnim kopijama. Nakon toga ništa od navedenog više ne čuvamo.')]),'Brisanje računa',False)
open('site/robots.txt','w').write('User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n'%U)
open('site/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>%s</loc><lastmod>%s</lastmod></url>\n'%(U+x,D) for x in ['']+[k+'/' for k in P]+['za-instruktore/'])+'</urlset>\n')
print('SEO',len(P)+1,'stranica')
