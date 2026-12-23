// シーズン特集の共通処理（トップページと season.html で使う）
window.SEASON = (() => {
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const day = d => { const [y, m, dd] = String(d).split('-').map(Number); return `${y}年${m}月${dd}日`; };
  // 今日の日付（YYYY-MM-DD）。公開前の特集を確かめるときは、アドレスに ?date=2027-01-01 のように付けて開く
  const today = () => {
    const q = new URLSearchParams(location.search).get('date');
    if (/^\d{4}-\d{2}-\d{2}$/.test(q || '')) return q;
    const n = new Date();
    return `${n.getFullYear()}-${String(n.getMonth() + 1).padStart(2, '0')}-${String(n.getDate()).padStart(2, '0')}`;
  };
  // from（公開日）が来ていない特集と、until（掲載の最終日）を過ぎた特集は出さない
  const load = () => fetch('data/season.json', { cache: 'no-cache' }).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(d => (d.features || []).filter(f => (!f.from || f.from <= today()) && (!f.until || today() <= f.until)));
  // 今月が months に入っている特集（data/season.json の並び順）。トップには全部出す
  const active = list => { const m = Number(today().slice(5, 7)); return list.filter(f => (f.months || []).includes(m)); };
  // いちばん目立たせる特集。今月の特集の先頭、なければいちばん新しい特集
  const current = list => active(list)[0] || list.slice().sort((a, b) => String(b.updated).localeCompare(String(a.updated)))[0] || null;
  return { esc, day, today, load, active, current };
})();
