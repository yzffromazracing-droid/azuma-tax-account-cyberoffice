// 税の豆知識：トップページの欄とアーカイブ（archive.html）で使う共通の部品。
// 投稿のデータは data/posts.json（GitHub Actions の「税の豆知識の更新」が4つの辞書のリポジトリから集めて作る）。
// データの文字はすべてエスケープしてから HTML にする。
window.TIPS = (() => {
  const TAXES = {
    consumption: { name: '消費税', dict: '消費税区分辞書', url: 'https://yzffromazracing-droid.github.io/consumption-tax-dictionary/' },
    income: { name: '所得税', dict: '所得税区分辞書', url: 'https://yzffromazracing-droid.github.io/income-tax-dictionary/' },
    corporate: { name: '法人税', dict: '法人税区分辞書', url: 'https://yzffromazracing-droid.github.io/corporate-income-tax/' },
    inheritance: { name: '相続税', dict: '相続税区分辞書', url: 'https://yzffromazracing-droid.github.io/inheritance-tax/' }
  };
  const ORDER = ['consumption', 'income', 'corporate', 'inheritance'];
  const WEEK = '日月火水木金土';

  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  // 本文中の URL はリンクにする（エスケープしたあとの文字で探す）
  const linkify = s => esc(s).replace(/https?:\/\/[^\s<>"']+/g, u => `<a href="${u}" target="_blank" rel="noopener">${u}</a>`);

  // "2026-12-20" → "2026年12月20日（日）"（日付だけの文字列は UTC として読まれるので、年月日に分けて作る）
  function dateLabel(d) {
    const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(d));
    if (!m) return esc(d);
    const t = new Date(+m[1], +m[2] - 1, +m[3]);
    return `${+m[1]}年${+m[2]}月${+m[3]}日（${WEEK[t.getDay()]}）`;
  }

  // Facebook の投稿のページ（post_id は「ページID_投稿ID」）
  function fbUrl(id) {
    const m = /^(\d+)_(\d+)$/.exec(String(id || ''));
    return m ? `https://www.facebook.com/${m[1]}/posts/${m[2]}` : '';
  }

  const anchor = p => `${p.tax}-${p.date}`;

  function card(p, fold) {
    const t = TAXES[p.tax];
    if (!t) return '';
    const fb = fbUrl(p.post_id);
    return `<article class="tip" id="${esc(anchor(p))}">
  <p class="meta"><span class="badge b-${esc(p.tax)}">${t.name}</span><time datetime="${esc(p.date)}">${dateLabel(p.date)}</time></p>
  <h3>${esc(p.title)}</h3>
  <div class="body${fold ? ' fold' : ''}">${linkify(p.body)}</div>
  ${fold ? '<button class="more" type="button" aria-expanded="false">続きを読む</button>' : ''}
  <p class="to-dict">詳しくは辞書でご確認ください。<a href="${t.url}" target="_blank" rel="noopener">${t.dict}を開く →</a></p>
  ${fb ? `<a class="fb" href="${fb}" target="_blank" rel="noopener">Facebookの投稿を見る</a>` : ''}
</article>`;
  }

  // 折りたたんだ本文：短くて折りたたむ必要がないものはボタンを外す。ボタンで開け閉めする
  function wireFolds(root) {
    root.querySelectorAll('.tip').forEach(a => {
      const body = a.querySelector('.body.fold'), btn = a.querySelector('.more');
      if (!body || !btn) return;
      if (body.scrollHeight <= body.clientHeight + 8) { body.classList.remove('fold'); btn.remove(); return; }
      btn.addEventListener('click', () => {
        const open = body.classList.toggle('fold') === false;
        btn.setAttribute('aria-expanded', String(open));
        btn.textContent = open ? '閉じる' : '続きを読む';
      });
    });
  }

  async function load() {
    const res = await fetch('data/posts.json', { cache: 'no-cache' });
    if (!res.ok) throw new Error(res.status);
    const list = await res.json();
    return (Array.isArray(list) ? list : [])
      .filter(p => p && TAXES[p.tax] && p.date)
      .sort((a, b) => String(b.date).localeCompare(String(a.date)) || ORDER.indexOf(a.tax) - ORDER.indexOf(b.tax));
  }

  return { TAXES, ORDER, esc, dateLabel, fbUrl, anchor, card, wireFolds, load };
})();
