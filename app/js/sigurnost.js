// Prijava kodom iz maila, prijavljivanje sadrzaja i blokiranje korisnika.
const REASONS = { uvreda: 'Uvrede ili uznemiravanje', lazno: 'Lažan profil ili recenzija', prevara: 'Prevara ili sumnjivo plaćanje', neprimjereno: 'Neprimjeren sadržaj', drugo: 'Nešto drugo' };
const WHAT = { profil: 'Profil', recenzija: 'Recenzija', ucenik: 'Učenik' };

export function createSafety({ sb, q, esc, toast, me, view, needLogin, refresh }) {
  const blocked = new Map();
  const data = o => esc(JSON.stringify(o));

  async function load() {
    blocked.clear();
    if (!me.session) return;
    const { data: rows } = await sb.from('blocks').select('blocked,label');
    (rows || []).forEach(r => blocked.set(r.blocked, r.label || 'Korisnik'));
  }

  /* ---------- list koji se podigne odozdo ---------- */
  function sheet(html, onOk) {
    const d = document.createElement('dialog');
    d.className = 'sheet';
    d.innerHTML = `<form method="dialog">${html}</form>`;
    document.body.append(d);
    d.addEventListener('close', () => d.remove());
    d.addEventListener('click', e => { if (e.target === d || e.target.closest('[data-close]')) d.close(); });
    d.querySelector('form').onsubmit = async e => {
      e.preventDefault();
      const ok = d.querySelector('.go');
      ok.disabled = true;
      try { await onOk(d); d.close(); } catch (err) { ok.disabled = false; d.querySelector('.err').textContent = err.message || 'Greška, pokušaj ponovno.'; }
    };
    d.showModal();
  }
  // Poruka greske ide u list, jer se toast ne vidi iza njega.
  const run = async p => { const { error } = await p; if (error) throw new Error(error.message); };

  function report(o) {
    if (needLogin()) return;
    sheet(`<h2>Prijavi: ${esc(o.name)}</h2><p class="sb">Prijavu vidi samo Lekcija. Osoba neće znati tko ju je poslao.</p>
      <label class="lab">Razlog<select name="reason">${Object.entries(REASONS).map(([k, n]) => `<option value="${k}">${n}</option>`).join('')}</select></label>
      <label class="lab">Što se dogodilo (nije obavezno)<textarea name="note" maxlength="500"></textarea></label>
      <p class="err" role="alert"></p><button class="go">Pošalji prijavu</button><button type="button" class="gh" data-close>Odustani</button>`,
    async d => {
      const f = d.querySelector('form').elements;
      await run(sb.from('reports').insert({ user_id: o.user || null, review_id: o.review || null, what: o.what, label: o.name, reason: f.reason.value, note: f.note.value.trim() || null }));
      toast('Prijava je poslana. Hvala!');
    });
  }

  function block(o) {
    if (needLogin()) return;
    sheet(`<h2>Blokirati: ${esc(o.name)}?</h2><p class="sb">Nećete više moći dogovarati nove satove, a sadržaj te osobe neće ti se prikazivati. Već dogovorene satove otkaži posebno. Blokadu možeš ukloniti na stranici Račun.</p>
      <p class="err" role="alert"></p><button class="go bad">Blokiraj</button><button type="button" class="gh" data-close>Odustani</button>`,
    async () => {
      await run(sb.from('blocks').insert({ blocked: o.user, label: o.name }));
      blocked.set(o.user, o.name);
      toast('Osoba je blokirana');
      if (o.what === 'profil') location.hash = '#/'; else refresh();
    });
  }

  function reject(o) {
    sheet(`<h2>Odbiti: ${esc(o.name)}?</h2><p class="sb">Profil se trajno briše i nestaje iz Admina. Osoba ne dobiva poruku.</p>
      <label class="check"><input type="checkbox" name="ban"> Lažan profil: blokiraj i račun</label>
      <p class="sb">Ako ne označiš, osoba može popraviti profil i ponovno ga poslati.</p>
      <p class="err" role="alert"></p><button class="go bad">Odbij profil</button><button type="button" class="gh" data-close>Odustani</button>`,
    async d => {
      await run(sb.rpc('admin_reject', { p_user: o.user, p_ban: d.querySelector('[name=ban]').checked }));
      toast('Profil je odbijen');
      refresh();
    });
  }

  view.addEventListener('click', async e => {
    const b = e.target.closest('[data-report],[data-block],[data-unblock],[data-reject]');
    if (!b) return;
    if (b.dataset.reject) return reject(JSON.parse(b.dataset.reject));
    if (b.dataset.report) return report(JSON.parse(b.dataset.report));
    if (b.dataset.block) return block(JSON.parse(b.dataset.block));
    await q(sb.from('blocks').delete().eq('blocked', b.dataset.unblock));
    blocked.delete(b.dataset.unblock);
    toast('Blokada je uklonjena');
    refresh();
  });

  const pair = (o, canBlock = true) => `<div class="safe"><button type="button" data-report="${data(o)}">${o.what === 'profil' ? 'Prijavi profil' : 'Prijavi'}</button>${canBlock ? `<button type="button" data-block="${data(o)}">Blokiraj</button>` : ''}</div>`;
  const mine = id => me.session?.user.id === id;

  return {
    blocked, load,
    dropBlocked(list, key) { for (let i = list.length - 1; i >= 0; i--) if (blocked.has(list[i][key])) list.splice(i, 1); },
    tutorActions: t => mine(t.id) ? '' : pair({ what: 'profil', user: t.id, name: t.display_name }),
    reviewActions: r => mine(r.student_id) ? '' : pair({ what: 'recenzija', user: r.student_id, review: r.id, name: 'recenzija, ' + r.display_name }, false),
    studentActions: b => pair({ what: 'ucenik', user: b.student_id, name: b.student_name || 'Učenik' }, !blocked.has(b.student_id)),
    blockedList: () => blocked.size ? `<h2 class="sec">Blokirani korisnici</h2>${[...blocked].map(([id, n]) => `<div class="kv"><span>${esc(n)}</span><button class="chip" data-unblock="${esc(id)}">Odblokiraj</button></div>`).join('')}` : '',

    async adminReports(box) {
      const [list, bans] = await Promise.all([
        q(sb.from('reports').select('*').eq('resolved', false).order('created_at', { ascending: false }).limit(50)),
        q(sb.from('bans').select('user_id'))]);
      const banned = new Set(bans.map(x => x.user_id));
      box.innerHTML = `<h2 class="sec">Prijave (${list.length})</h2>${list.map(r => `<div class="bk hl"><h3><span>${esc(r.label || 'Bez imena')}</span><span class="pill pending">${WHAT[r.what]}</span></h3>
        <div class="sb">${REASONS[r.reason]} · ${new Date(r.created_at).toLocaleDateString('hr')}</div>${r.note ? `<p>${esc(r.note)}</p>` : ''}
        <div class="row2"><button data-done="${r.id}">Riješeno</button>${r.review_id ? `<button data-hide="${r.review_id}">Sakrij recenziju</button>` : ''}${r.user_id ? `<button data-ban="${esc(r.user_id)}" data-on="${!banned.has(r.user_id)}">${banned.has(r.user_id) ? 'Vrati korisnika' : 'Isključi korisnika'}</button>` : ''}</div></div>`).join('') || '<p class="note">Nema otvorenih prijava.</p>'}`;
      box.onclick = async e => {
        const b = e.target.closest('button');
        if (!b) return;
        if (b.dataset.done) await q(sb.from('reports').update({ resolved: true }).eq('id', b.dataset.done));
        else if (b.dataset.hide) { await q(sb.from('reviews').update({ hidden: true }).eq('id', b.dataset.hide)); toast('Recenzija je sakrivena'); }
        else if (b.dataset.ban) {
          const on = b.dataset.on === 'true';
          if (on && !confirm('Isključiti korisnika? Profil nestaje s popisa, a budući satovi se otkazuju.')) return;
          await q(sb.rpc('admin_ban', { p_user: b.dataset.ban, p_on: on }));
          toast(on ? 'Korisnik je isključen' : 'Korisnik je vraćen');
        }
        this.adminReports(box);
      };
    },

    rejectBtn: t => t.approved ? '' : `<button type="button" data-reject="${data({ user: t.id, name: t.display_name })}">Odbij</button>`,
    roomHint: b => /\.daily\.co\//.test(b.room_url || '') && Date.parse(b.starts_at) - 6e5 > Date.now() ? '<span class="sb" style="flex-basis:100%">Učionica se otvara 10 minuta prije sata.</span>' : '',

    async adminVideo(box) {
      const v = await q(sb.rpc('admin_video'));
      const pct = Math.min(100, Math.round(v.minuta / v.limit * 100));
      box.innerHTML = `<h2 class="sec">Video za online satove</h2>
        <div class="kv"><span>Daily</span><b>${v.ceka ? 'Provjeravam ključ…' : v.domena ? 'Spojeno: ' + esc(v.domena) + '.daily.co' : 'Nije spojeno'}</b></div>
        ${v.domena ? `<div class="kv"><span>Ovaj mjesec</span><b>${v.minuta} od ${v.limit} min (${pct}%)</b></div><p class="sb">${v.satova} online satova. Sat koji još nije završio računa se kao 140 minuta, a nakon njega upiše se stvarna potrošnja. Na granici se novi online satovi zaustavljaju, pa nema naplate bez tebe.</p>` : ''}
        ${v.poruka ? `<p class="err" role="alert">${esc(v.poruka)}</p>` : ''}
        ${v.domena || v.ceka ? '' : `<form><label class="lab">Daily API ključ<input class="inp" name="k" type="password" autocomplete="off" required></label><p class="err" role="alert"></p><button class="go">Spoji Daily</button></form><p class="sb">Ključ ide izravno na server i ovdje se više ne prikazuje.</p>`}`;
      if (v.ceka) setTimeout(() => box.isConnected && this.adminVideo(box), 8000);
      const f = box.querySelector('form');
      if (f) f.onsubmit = async e => {
        e.preventDefault();
        const b = f.querySelector('.go'); b.disabled = true;
        try { await run(sb.rpc('admin_video_key', { p: f.k.value })); this.adminVideo(box); } catch (err) { b.disabled = false; f.querySelector('.err').textContent = err.message; }
      };
    },

    /* ---------- kod iz maila ---------- */
    codePage(email) {
      view.innerHTML = `<h1 class="hello">Upiši kod</h1><p class="sb">Poslali smo ga na <b>${esc(email)}</b>. Ako ne stigne za minutu, provjeri neželjenu poštu.</p>
        <form id="cf"><label class="lab">Kod iz maila<input class="inp code" id="cc" inputmode="numeric" autocomplete="one-time-code" maxlength="12" required></label>
        <p class="err" role="alert" id="ce"></p><button class="go" id="co">Prijavi se</button></form>
        <button class="gh" id="again" disabled></button><button class="gh" id="other">Promijeni email</button>`;
      const $ = s => view.querySelector(s), again = $('#again');
      let left = 60;
      const tick = () => { if (!again.isConnected) return; again.disabled = left > 0; again.textContent = left > 0 ? `Novi kod za ${left} s` : 'Pošalji novi kod'; if (left-- > 0) setTimeout(tick, 1000); };
      tick();
      $('#cc').focus();
      let busy = false;
      const submit = async () => {
        const token = $('#cc').value.replace(/\D/g, '');
        if (busy) return;
        if (token.length < 6) { $('#ce').textContent = 'Kod ima najmanje 6 brojki.'; return; }
        busy = true; $('#co').disabled = true; $('#ce').textContent = '';
        const { error } = await sb.auth.verifyOtp({ email, token, type: 'email' });
        busy = false;
        if (error && $('#co')) { $('#co').disabled = false; $('#ce').textContent = error.status === 429 ? 'Previše pokušaja. Pričekaj koju minutu.' : 'Kod nije točan ili je istekao. Provjeri ga ili zatraži novi.'; $('#cc').select(); }
      };
      $('#cf').onsubmit = e => { e.preventDefault(); submit(); };
      again.onclick = async () => {
        again.disabled = true;
        const { error } = await sb.auth.signInWithOtp({ email, options: { emailRedirectTo: location.origin + location.pathname } });
        toast(error ? 'Kod nije poslan. Pokušaj za minutu.' : 'Novi kod je poslan');
        left = 60; tick();
      };
      $('#other').onclick = refresh;
    }
  };
}
