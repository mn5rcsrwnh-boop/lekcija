// Uzme aplikaciju s app.lekcija.ba i zapakira je tako da sve sto treba bude u mobilnoj aplikaciji.
import { mkdir, writeFile, rm, readFile } from 'node:fs/promises';
import * as esbuild from 'esbuild';
import sharp from 'sharp';
const BASE = 'https://app.lekcija.ba/';
// Datoteke koje su u spremistu imaju prednost: server ih preuzme tek za par minuta.
const get = async (p, bin) => { if (p) try { return await readFile('../app/' + p, bin ? undefined : 'utf8'); } catch { /* samo na serveru */ } const r = await fetch(BASE + p + '?m=' + Date.now()); if (!r.ok) throw new Error(p + ' ' + r.status); return bin ? Buffer.from(await r.arrayBuffer()) : r.text(); };
await rm('www', { recursive: true, force: true }); await rm('src', { recursive: true, force: true });
for (const d of ['www/css', 'src', 'assets']) await mkdir(d, { recursive: true });

for (const f of ['app.js', 'config.js', 'sigurnost.js']) {
  let s = await get('js/' + f);
  s = s.replace(/(from\s+'\.\/[\w-]+\.js)\?v=\w+'/g, "$1'").replace(/'https:\/\/cdn\.jsdelivr\.net\/npm\/@supabase\/supabase-js@2\/\+esm'/, "'@supabase/supabase-js'");
  if (/from\s+'https:/.test(s)) throw new Error('vanjski kod u ' + f);
  await writeFile('src/' + f, s);
}
await writeFile('src/main.js', "import '@fontsource-variable/dm-sans';\nimport '../native.js';\nimport './app.js';\n");
await esbuild.build({ entryPoints: ['src/main.js'], bundle: true, format: 'esm', target: ['safari16', 'chrome111'], outdir: 'www', loader: { '.woff2': 'file' }, minify: true });

for (const f of ['app.css', 'ios.css']) await writeFile('www/css/' + f, (await get('css/' + f)).replaceAll("'DM Sans'", "'DM Sans Variable'"));
let h = await get('');
const files = new Set([...h.matchAll(/(?:src|href)="((?!https?:|#|data:)[^"?]+\.(?:svg|png))[^"]*"/g)].map(m => m[1].replace(/^\.?\//, '')));
for (const f of files) { await mkdir('www/' + f.split('/').slice(0, -1).join('/'), { recursive: true }); await writeFile('www/' + f, await get(f, true)); }
h = h.replace(/<link[^>]+(?:fonts\.g|rel="manifest"|rel="preconnect")[^>]*>\s*/g, '')
  .replace(/<script[^>]*src="[^"]*js\/app\.js[^"]*"[^>]*><\/script>/, '<script type="module" src="main.js"></script>')
  .replace('</head>', '<link rel="stylesheet" href="main.css">\n<link rel="stylesheet" href="css/native.css">\n</head>');
if (!h.includes('main.js')) throw new Error('index.html: skripta nije nadjena');
if (!/viewport-fit=cover/.test(h)) h = h.replace(/(<meta name="viewport" content="[^"]*)"/, '$1, viewport-fit=cover"');
await writeFile('www/index.html', h);
// Paketi za instruktore (digitalna pretplata) nisu u mobilnoj aplikaciji: Apple 3.1.1.
await writeFile('www/css/native.css', `a.chip[href="#/instruktor/paket"]{display:none!important}\nbody{-webkit-user-select:none;user-select:none}input,textarea,.legal,.rv p{-webkit-user-select:text;user-select:text}\n`);

const svg = await get('icons/icon.svg', true);
const flat = { background: '#F0532D' };
await sharp(svg, { density: 600 }).resize(1024, 1024).flatten(flat).png().toFile('assets/icon-only.png');
await sharp(await get('icons/icon-maskable.svg', true).catch(() => svg), { density: 600 }).resize(1024, 1024).flatten(flat).png().toFile('assets/icon-foreground.png');
await sharp({ create: { width: 1024, height: 1024, channels: 3, ...flat } }).png().toFile('assets/icon-background.png');
const logo = await sharp(svg, { density: 600 }).resize(420, 420).png().toBuffer();
for (const [n, c] of [['splash', '#F6F2EC'], ['splash-dark', '#F6F2EC']]) await sharp({ create: { width: 2732, height: 2732, channels: 3, background: c } }).composite([{ input: logo }]).png().toFile(`assets/${n}.png`);
console.log('WEB OK', [...files].join(' '));
