// シーズン特集の共通処理（トップページと season.html で使う）
window.SEASON = (() => {
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const day = d => { const [y, m, dd] = String(d).split('-').map(Number); return `${y}年${m}月${dd}日`; };
  const load = () => fetch('data/season.json', { cache: 'no-cache' }).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(d => d.features || []);
  // 今月が months に入っている特集を選ぶ。なければ、いちばん新しい特集
  const current = (list, now = new Date()) => {
    const m = now.getMonth() + 1;
    return list.find(f => (f.months || []).includes(m)) || list.slice().sort((a, b) => String(b.updated).localeCompare(String(a.updated)))[0] || null;
  };
  return { esc, day, load, current };
})();
