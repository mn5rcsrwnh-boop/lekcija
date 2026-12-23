// Ono sto mobilna aplikacija ima, a web nema: podsjetnici, kalendar, video u aplikaciji, tipka natrag.
import { Capacitor } from '@capacitor/core';
import { App } from '@capacitor/app';
import { Browser } from '@capacitor/browser';
import { Filesystem, Directory, Encoding } from '@capacitor/filesystem';
import { LocalNotifications } from '@capacitor/local-notifications';
import { Share } from '@capacitor/share';

if (Capacitor.isNativePlatform()) {
  document.documentElement.classList.add('native', Capacitor.getPlatform());

  // Vanjski linkovi (online ucionica) otvaraju se unutar aplikacije; .ics ide u kalendar preko dijeljenja.
  const blobs = new Map(), make = URL.createObjectURL.bind(URL);
  URL.createObjectURL = b => { const u = make(b); blobs.set(u, b); return u; };
  document.addEventListener('click', async e => {
    const a = e.target.closest?.('a');
    if (!a) return;
    if (a.download && blobs.has(a.href)) {
      e.preventDefault();
      const data = await blobs.get(a.href).text(); blobs.delete(a.href);
      const { uri } = await Filesystem.writeFile({ path: a.download, data, directory: Directory.Cache, encoding: Encoding.UTF8 });
      Share.share({ title: 'Dodaj u kalendar', files: [uri] }).catch(() => {});
    } else if (/^https:/.test(a.href)) { e.preventDefault(); Browser.open({ url: a.href, toolbarColor: '#F5F2EE' }); }
  }, true);

  // Podsjetnik sat vremena prije potvrdjenog sata. Dopustenje se trazi tek kad postoji prvi takav sat.
  let last = '';
  async function remind(rows) {
    const soon = rows.filter(b => b.status === 'confirmed' && Date.parse(b.starts_at) - 36e5 > Date.now()).sort((a, b) => a.starts_at.localeCompare(b.starts_at)).slice(0, 50);
    const key = JSON.stringify(soon.map(b => [b.id, b.starts_at]));
    if (key === last) return;
    if (soon.length && (await LocalNotifications.requestPermissions()).display !== 'granted') return;
    last = key;
    const old = (await LocalNotifications.getPending()).notifications;
    if (old.length) await LocalNotifications.cancel({ notifications: old });
    if (soon.length) await LocalNotifications.schedule({ notifications: soon.map(b => ({
      id: Number(b.id), title: 'Sat za 1 sat', body: `${b.subject}, ${new Date(b.starts_at).toLocaleTimeString('hr', { hour: '2-digit', minute: '2-digit' })}${b.mode === 'online' ? ', online' : ''}`,
      schedule: { at: new Date(Date.parse(b.starts_at) - 36e5), allowWhileIdle: true } })) });
  }
  const raw = window.fetch.bind(window);
  window.fetch = async (...a) => {
    const r = await raw(...a), u = String(a[0]?.url || a[0]), m = (a[1]?.method || a[0]?.method || 'GET').toUpperCase();
    // Samo cijeli popisi termina, ne tjedni prikaz kalendara.
    if (m === 'GET' && r.ok && u.includes('/rest/v1/bookings') && !u.includes('starts_at=')) r.clone().json().then(d => Array.isArray(d) && remind(d)).catch(() => {});
    return r;
  };

  App.addListener('backButton', () => {
    const d = document.querySelector('dialog[open]');
    if (d) d.close(); else if (/^#?\/?$/.test(location.hash)) App.exitApp(); else history.back();
  });
}
