function buildSlots(avail, busy) {
  const out = [], earliest = Date.now() + leadMs();
  for (let i = 0; i < 14; i++) {
    const d = new Date(); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() + i);
    const times = new Set();
    for (const a of avail.filter(a => (a.datum ? a.datum === isoDay(d) : a.weekday === d.getDay()))) {
      const [sh, sm] = a.start_time.split(':').map(Number), [eh, em] = a.end_time.split(':').map(Number);
      for (let m = sh * 60 + sm; m + 45 <= eh * 60 + em; m += 60) {
        const s = new Date(d); s.setHours(0, m, 0, 0);
        if (s.getTime() >= earliest && !busy.has(s.getTime())) times.add(s.getTime());
      }
    }
    out.push({ date: d, slots: [...times].sort((a, b) => a - b).map(t => new Date(t)) });
  }
  return out;
}
// Koliko prije sata se jos moze rezervirati: 30 minuta. Iznimka samo 26.12.2026.: do samog pocetka.
function leadMs() { return isoDay(new Date()) === '2026-12-26' ? 0 : 30 * 6e4; }
function isoDay(d) { return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; }
/*---*/
async function tutorAvailability(box, once = false) {
  const today = isoDay(new Date()), order = [1, 2, 3, 4, 5, 6, 0];
  const rows = (await q(sb.from('availability').select('*').eq('tutor_id', uid()).order('weekday').order('start_time'))).filter(r => !r.datum || r.datum >= today);
  const day = r => (r.datum ? fmtDate(new Date(r.datum + 'T00:00')) : DAYS_FULL[r.weekday]);
  const list = (title, L) => (L.length ? `<h2 class="sec">${title}</h2>${L.map(r => `<div class="kv"><span>${day(r)}</span><span>${r.start_time.slice(0, 5)} – ${r.end_time.slice(0, 5)} <button class="chip" data-del="${r.id}" aria-label="Obriši ${day(r)} ${r.start_time.slice(0, 5)}">Obriši</button></span></div>`).join('')}` : '');
  const weekly = rows.filter(r => !r.datum).sort((a, b) => order.indexOf(a.weekday) - order.indexOf(b.weekday) || a.start_time.localeCompare(b.start_time));
  const dated = rows.filter(r => r.datum).sort((a, b) => (a.datum + a.start_time).localeCompare(b.datum + b.start_time));
  box.innerHTML = `<p class="sb">Upiši kad možeš držati satove. Aplikacija od toga pravi termine od 45 minuta, jedan svakih sat vremena.</p>
    <h2 class="sec">Novi termin</h2>
    <div class="seg" role="group" aria-label="Ponavljanje"><button type="button" data-once="" aria-pressed="${!once}">Svaki tjedan</button><button type="button" data-once="1" aria-pressed="${once}">Samo jedan dan</button></div>
    <form id="af" class="av-row">
      ${once ? `<label class="lab w">Datum<input class="inp" id="wd" type="date" required min="${today}" value="${today}"></label>`
    : `<label class="lab w">Dan<select id="wd" required><option value="" selected disabled>Odaberi dan</option>${order.map(i => `<option value="${i}">${DAYS_FULL[i]}</option>`).join('')}</select></label>`}
      <label class="lab">Od<input class="inp" id="st" type="time" required step="900"></label>
      <label class="lab">Do<input class="inp" id="et" type="time" required step="900"></label>
      <button aria-label="Dodaj termin">+</button>
    </form>
    ${list('Samo jedan dan', dated)}${list('Svaki tjedan', weekly)}
    ${rows.length ? '' : '<p class="note">Još nema rasporeda.</p>'}`;
  const min = v => { const [h, m] = v.split(':').map(Number); return h * 60 + m; };
  box.querySelectorAll('[data-once]').forEach(b => b.onclick = () => tutorAvailability(box, !!b.dataset.once));
  box.querySelectorAll('[data-del]').forEach(b => b.onclick = async () => { await q(sb.from('availability').delete().eq('id', b.dataset.del)); toast('Termin je obrisan'); tutorAvailability(box, once); });
  $('#st').onchange = () => { const v = $('#st').value; if (v && !$('#et').value && min(v) < 23 * 60) $('#et').value = `${String(+v.slice(0, 2) + 1).padStart(2, '0')}:${v.slice(3, 5)}`; };
  $('#af').onsubmit = async e => {
    e.preventDefault();
    const btn = $('#af button'); if (btn.disabled) return;
    const v = $('#wd').value, a = $('#st').value, z = $('#et').value;
    if (!v || !a || !z) return toast('Odaberi dan i vrijeme');
    if (min(z) - min(a) < 45) return toast('Termin mora trajati barem 45 minuta');
    const wd = once ? new Date(v + 'T00:00').getDay() : +v;
    if (once) {
      const last = new Date(v + 'T00:00'); last.setMinutes(min(a) + Math.floor((min(z) - min(a) - 45) / 60) * 60);
      if (last.getTime() < Date.now() + leadMs()) return toast(leadMs() ? 'Prekasno: sat se rezervira najkasnije 30 minuta prije početka' : 'To vrijeme je već prošlo');
    }
    if (rows.some(r => r.weekday === wd && (!r.datum || (once && r.datum === v)) && min(r.start_time) < min(z) && min(a) < min(r.end_time))) return toast('To vrijeme već imaš u rasporedu');
    btn.disabled = true;
    try {
      await q(sb.from('availability').insert({ tutor_id: uid(), weekday: wd, start_time: a, end_time: z, datum: once ? v : null }));
      toast('Termin je dodan'); tutorAvailability(box, once);
    } catch (err) { btn.disabled = false; }
  };
}
