# Novi izgled (Apple smjernice): ukljuci css/ios.css, ikone u izborniku i bolji prazan popis.
# Sve ili nista: ako ijedno mjesto nije nadjeno, nista se ne mijenja. Smije se pokretati vise puta.
import re,os,shutil,sys
A=(sys.argv[1] if len(sys.argv)>1 else '/opt/lekcija')+'/app/'
V='5'
def rd(f): return open(A+f,encoding='utf-8').read()
def sub1(s,old,new,ime):
    # razmaci i novi redovi se ne racunaju
    p=r'\s+'.join(re.escape(x) for x in old.split())
    s,n=re.subn(p,lambda m:new,s)
    if n!=1: raise SystemExit('izgled: %s nadjeno %d puta'%(ime,n))
    return s
out={}
if not os.path.exists(A+'css/ios.css'): raise SystemExit('izgled: nema css/ios.css')

s=rd('index.html')
if 'css/ios.css' not in s:
    s,n=re.subn(r'<link\b[^>]*css/app\.css[^>]*>',lambda m:m.group(0)+'\n<link rel="stylesheet" href="css/ios.css?v='+V+'">',s)
    if n!=1: raise SystemExit('izgled: app.css u index.html nadjeno %d puta'%n)
else: s=re.sub(r'css/ios\.css(\?v=\w+)?','css/ios.css?v='+V,s)
# Uvijek svijetlo: jedna boja trake umjesto svijetle i tamne.
if 'prefers-color-scheme' in s:
    s=re.sub(r'<meta name="theme-color"[^>]*prefers-color-scheme: dark[^>]*>\s*','',s)
    s,n=re.subn(r'<meta name="theme-color"[^>]*prefers-color-scheme[^>]*>','<meta name="theme-color" content="#F6F2EC">',s)
    if n!=1: raise SystemExit('izgled: boja trake nadjeno %d puta'%n)
out['index.html']=s

s=rd('js/app.js')
if 'const ICONS' not in s:
    s=sub1(s,"function renderNav(cur) {","""const ICONS = {
  '': '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5"/>',
  moji: '<rect x="3.5" y="5" width="17" height="15.5" rx="3.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
  instruktor: '<path d="M2.5 9.5 12 5l9.5 4.5L12 14z"/><path d="M6.5 11.8v4.4c1.4 1.5 3.3 2.3 5.5 2.3s4.1-.8 5.5-2.3v-4.4M21.5 9.5v5"/>',
  admin: '<path d="M12 3 4.5 6v5.5c0 4.4 3 7.9 7.5 9.5 4.5-1.6 7.5-5.1 7.5-9.5V6z"/><path d="m9 12 2.2 2.2L15.3 10"/>',
  racun: '<circle cx="12" cy="8" r="4"/><path d="M4.5 20.5c.8-3.8 3.7-6 7.5-6s6.7 2.2 7.5 6"/>'
};
ICONS.prijava = ICONS.racun;
function renderNav(cur) {""",'renderNav')
    s=sub1(s,"""'aria-current="page"' : ''}>${n}</a>`""","""'aria-current="page"' : ''}><svg viewBox="0 0 24 24" aria-hidden="true">${ICONS[k]}</svg>${n}</a>`""",'izbornik')
    s=sub1(s,"function drawList() {","""function emptyState() {
  const art = '<svg viewBox="0 0 88 64" aria-hidden="true"><rect x="24" y="4" width="22" height="56" rx="11" fill="var(--acc)"/><circle cx="61" cy="49" r="11" fill="var(--ink)"/></svg>';
  if (!tutorsCache.length) return `<div class="empty">${art}<h2>Instruktori se tek prijavljuju</h2><p>Lekcija upravo kreće. Držiš instrukcije? Otvori profil među prvima.</p><a href="#/prijava?uloga=instruktor">Postani instruktor</a></div>`;
  return `<div class="empty">${art}<h2>Nema instruktora za ovaj izbor</h2><p>Probaj drugi grad ili predmet, ili uključi online satove.</p><button type="button" data-clear>Očisti filtere</button></div>`;
}
view.addEventListener('click', e => {
  if (!e.target.closest('[data-clear]')) return;
  Object.assign(ui, { mode: 'Sve', sub: null, city: 'Sve', lvl: 'Sve', q: '' });
  home();
});
function drawList() {""",'drawList')
    s=sub1(s,"""'<p class="note">Nema instruktora za ove filtere.</p>'""","emptyState()",'prazan popis')
    s=sub1(s,"${feat.length + L.length} instruktora</div>","${feat.length + L.length} ${(feat.length + L.length) % 10 === 1 && (feat.length + L.length) % 100 !== 11 ? 'instruktor' : 'instruktora'}</div>",'broj')
    s=sub1(s,"<option>Sve</option>${opt(LEVELS, ui.lvl)}",'<option value="Sve">Sve razine</option>${opt(LEVELS, ui.lvl)}','razine')
    s=sub1(s,"const box = $('#tab');","const box = $('#tab');\n  view.querySelector('.chips [aria-pressed=true]')?.scrollIntoView({ block: 'nearest', inline: 'center' });",'kartice')
out['js/app.js']=s

s=rd('sw.js')
if 'css/ios.css' not in s: s=sub1(s,"'css/app.css',","'css/app.css', 'css/ios.css',",'sw')
out['sw.js']=s

for f,s in out.items():
    if s==rd(f): continue
    if not os.path.exists(A+f+'.prije-izgleda'): shutil.copy2(A+f,A+f+'.prije-izgleda')
    open(A+f+'.novo','w',encoding='utf-8').write(s); shutil.copymode(A+f,A+f+'.novo'); os.replace(A+f+'.novo',A+f)
print('IZGLED OK '+V)
