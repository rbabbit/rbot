(() => {
  'use strict';
  const directory = document.querySelector('[data-equipment-directory]');
  const back = document.querySelector('[data-equipment-back]');
  const allowed = ['q', 'category', 'mode', 'ruleset', 'family'];
  if (back) {
    const from = new URLSearchParams(location.search).get('from');
    if (from && from.length < 2000) {
      const supplied = new URLSearchParams(from), safe = new URLSearchParams();
      for (const key of allowed) if (supplied.get(key)) safe.set(key, supplied.get(key));
      back.href = '/equipment/' + (safe.size ? '?' + safe : '');
    }
  }
  if (!directory) return;
  const results = document.getElementById('equipment-results');
  const count = document.getElementById('equipment-count');
  const more = document.getElementById('equipment-more');
  const loading = document.getElementById('equipment-loading');
  let query = {};
  let payload, matches = [], shown = 36;
  const escape = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  function applyQuery() {
    const params = new URLSearchParams(location.search);
    query = Object.fromEntries(allowed.map(key => [key, (params.get(key) || '').trim()]));
  }
  applyQuery();
  function icon(record) {
    if (!record.image) return `<div class="eq-icon eq-icon-missing"><span aria-hidden="true">—</span><small>${record.artStatus === 'blocked-license' ? 'Artwork under licence review' : 'Artwork unavailable'}</small></div>`;
    const dimensions = record.dimensions || [60, 46];
    return `<div class="eq-icon"><img src="${escape(record.image)}" width="${Number(dimensions[0])}" height="${Number(dimensions[1])}" alt="${escape(record.name)} research illustration" loading="lazy" decoding="async"></div>`;
  }
  function card(record) {
    const family = payload.familyLabels[record.families[0]] || payload.categoryLabels[record.category];
    const from = location.search ? '?from=' + encodeURIComponent(location.search) : '';
    return `<article class="eq-card"><a href="/equipment/${encodeURIComponent(record.slug)}/${from}">${icon(record)}<div class="eq-card-copy"><span class="eq-kind">${escape(payload.categoryLabels[record.category])}</span><h3>${escape(record.name)}</h3><p>${escape(family)}</p><span class="eq-profile">${escape(record.profileLabel)}</span><small class="eq-native-id">${escape(record.nativeId)}</small></div></a></article>`;
  }
  function render() {
    const visible = matches.slice(0, shown);
    results.innerHTML = visible.map(card).join('') || '<div class="eq-empty"><h3>No matching equipment</h3><a class="button" href="/equipment/">Return to all equipment</a></div>';
    count.textContent = `${matches.length.toLocaleString()} matching records · ${visible.length.toLocaleString()} shown`;
    more.hidden = shown >= matches.length;
    more.textContent = `Show ${Math.max(0, Math.min(36, matches.length - shown))} more`;
  }
  function filter() {
    if (!payload) return;
    const q = query.q.toLocaleLowerCase();
    matches = payload.records.filter(record => (!q || record.search.includes(q)) &&
      (!query.category || record.category === query.category) &&
      (!query.mode || record.modes.includes(query.mode)) &&
      (!query.ruleset || record.ruleset === query.ruleset) &&
      (!query.family || record.families.includes(query.family)));
    shown = 36;
    render();
  }
  more.addEventListener('click', () => { shown += 36; render(); });
  window.addEventListener('popstate', () => { applyQuery(); filter(); });
  fetch(directory.dataset.indexUrl).then(response => {
    if (!response.ok) throw new Error('Equipment index unavailable');
    return response.json();
  }).then(data => {
    if (!Array.isArray(data.records) || data.count !== data.records.length) throw new Error('Incomplete equipment index');
    payload = data;
    for (const record of payload.records) record.search = [record.name, record.nativeId, record.profileLabel,
      ...record.families.map(f => payload.familyLabels[f] || f)].join(' ').toLocaleLowerCase();
    loading.hidden = true;
    filter();
  }).catch(() => {
    loading.textContent = 'The equipment index could not be loaded. The first 36 unfiltered source records remain available above. Reload to retry.';
    loading.classList.add('eq-index-error');
    more.hidden = true;
  });
})();
