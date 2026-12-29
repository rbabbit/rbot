(() => {
  'use strict';

  const modes = new Map([
    ['campaign', 'Campaign'], ['towers', 'Tower Defence'], ['quick-towers', 'Tower Rush'],
    ['maze-escort', 'Tower Run'], ['ffa', 'Free for All'], ['challenge', 'Challenge'],
    ['survival', 'Survival'], ['maps', 'Custom maps'], ['crystal-skirmish', 'Crystal Skirmish'],
    ['duel', 'Duel'], ['multiplayer', 'Multiplayer'],
  ]);
  const outcomes = new Map([['win', 'Victory'], ['loss', 'Defeat'], ['draw', 'Draw'], ['finished', 'Finished']]);
  const difficulties = new Map([['easy', 'Easy'], ['medium', 'Medium'], ['hard', 'Hard'], ['insane', 'Insane']]);
  const get = id => document.getElementById(id);
  const integer = new Intl.NumberFormat('en-GB');
  const fullDate = new Intl.DateTimeFormat('en-GB', {
    dateStyle: 'medium', timeStyle: 'short', hourCycle: 'h23', timeZone: 'UTC',
  });
  const shortDate = new Intl.DateTimeFormat('en-GB', {day: 'numeric', month: 'short', timeZone: 'UTC'});
  const modeLabel = mode => modes.get(mode) || 'Warzone';
  const value = number => Number.isFinite(number) ? integer.format(number) : '—';
  const battleTime = battle => Number.isFinite(battle.engineSeconds) && battle.engineSeconds > 0 ? battle.engineSeconds : battle.seconds;
  const query = new URLSearchParams(location.search);
  const modeSelect = get('battle-mode');
  const rangeSelect = get('activity-range');
  const battleList = get('battle-list');
  const battleStatus = get('battle-status');
  const more = get('more-battles');

  let activeMode = modes.has(query.get('mode')) ? query.get('mode') : '';
  let activeDays = ['7', '30', '90'].includes(query.get('days')) ? query.get('days') : '30';
  let nextCursor;
  let feedRequest;
  let activityRequest;

  function element(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  async function fetchJson(path, signal) {
    const response = await fetch(path, {signal, headers: {Accept: 'application/json'}});
    if (!response.ok) {
      const error = new Error('Could not load the requested data');
      error.status = response.status;
      throw error;
    }
    return response.json();
  }

  const maps = fetchJson('/assets/player-maps/catalog.json').catch(() => ({}));

  function duration(seconds) {
    if (!Number.isFinite(seconds)) return '—';
    const total = Math.max(0, Math.floor(seconds));
    const hours = Math.floor(total / 3600);
    const minutes = Math.floor(total % 3600 / 60);
    if (!hours && !minutes) return `${total}s`;
    return hours ? `${hours}h ${minutes}m` : `${minutes}m ${total % 60}s`;
  }

  function matchTime(iso) {
    const date = new Date(iso);
    if (!iso || Number.isNaN(date.getTime())) return element('span', '', 'Report time unavailable');
    const time = element('time', '', `${fullDate.format(date)} UTC`);
    time.dateTime = date.toISOString();
    return time;
  }

  function panel(container, title, description, retry) {
    container.replaceChildren(element('strong', '', title), element('p', '', description));
    if (retry) {
      const button = element('button', 'button', 'Try again');
      button.type = 'button';
      button.addEventListener('click', retry, {once: true});
      container.append(button);
    }
  }

  function mapGraphic(row, catalogue) {
    const info = catalogue[row.mode]?.[row.map];
    const preview = info?.preview;
    const figure = element('figure', 'map-media');
    const missing = element('figcaption', '', 'Map preview unavailable');
    figure.append(missing);
    if (typeof preview === 'string' && /^\/assets\/player-maps\/[a-z0-9-]+\.webp$/.test(preview)) {
      const img = element('img');
      img.alt = `Overhead map preview of ${row.map}`;
      img.loading = 'lazy';
      img.decoding = 'async';
      img.addEventListener('error', () => { img.remove(); missing.hidden = false; }, {once: true});
      img.src = preview;
      figure.append(img);
      missing.hidden = true;
    }
    return {figure, info};
  }

  function pageLink(battleId) {
    const params = new URLSearchParams();
    if (battleId) params.set('battle', battleId);
    if (activeMode) params.set('mode', activeMode);
    if (activeDays !== '30') params.set('days', activeDays);
    return '/players' + (params.size ? `?${params}` : '') + (battleId ? '' : '#recent-battles');
  }

  function resultBadge(battle) {
    const badge = element('span', 'result-label', outcomes.get(battle.result) || 'Result unavailable');
    badge.dataset.result = battle.result;
    return badge;
  }

  function battleCard(battle, catalogue) {
    const card = element('a', 'battle-card');
    card.href = pageLink(battle.id);
    const {figure} = mapGraphic(battle, catalogue);
    const content = element('div', 'card-content');
    const upper = element('div', 'card-upper');
    const label = battle.kind === 'multiplayer-report' ? 'Multiplayer report' : modeLabel(battle.mode);
    upper.append(element('span', 'card-mode', label), resultBadge(battle));
    const metadata = element('p', 'data-line');
    metadata.append(matchTime(battle.reportedAt), element('span', '', duration(battleTime(battle))));
    content.append(upper, element('h3', '', battle.map), metadata, element('p', 'card-action', 'Open battle report →'));
    card.append(figure, content);
    return card;
  }

  async function loadFeed(append = false) {
    if (!append) {
      feedRequest?.abort();
      nextCursor = undefined;
      battleList.replaceChildren();
      battleStatus.hidden = false;
      battleStatus.textContent = 'Loading battle reports…';
    }
    const request = new AbortController();
    feedRequest = request;
    more.hidden = true;
    battleList.setAttribute('aria-busy', 'true');
    const params = new URLSearchParams({limit: '12'});
    if (activeMode) params.set('mode', activeMode);
    if (append && nextCursor) params.set('before', nextCursor);
    try {
      const [page, catalogue] = await Promise.all([fetchJson(`/players/battles.json?${params}`, request.signal), maps]);
      if (request.signal.aborted) return;
      battleList.append(...page.battles.map(battle => battleCard(battle, catalogue)));
      nextCursor = page.nextCursor;
      more.hidden = !nextCursor;
      battleStatus.hidden = battleList.childElementCount !== 0;
      if (!battleStatus.hidden) {
        const description = activeMode ? 'Choose another mode or see the community activity below.'
          : 'Individual battle reports will appear here as newer game builds send their results. Earlier games are included in the community totals.';
        panel(battleStatus, activeMode ? 'No battle reports for this mode' : 'The battlefield is quiet', description);
      }
    } catch (error) {
      if (request.signal.aborted) return;
      battleStatus.hidden = false;
      panel(battleStatus, 'Battle reports are unavailable', 'The battle feed could not be loaded.', () => loadFeed(append));
    } finally {
      if (!request.signal.aborted) battleList.setAttribute('aria-busy', 'false');
    }
  }

  function activityTiles(rows) {
    const list = element('dl', 'summary-stats');
    for (const [label, text] of rows) {
      const tile = element('div');
      tile.append(element('dt', '', label), element('dd', '', text));
      list.append(tile);
    }
    return list;
  }

  function rankedMaps(reports, catalogue) {
    const byMap = new Map();
    for (const row of reports) {
      const key = `${row.mode}/${row.map}`;
      let total = byMap.get(key);
      if (!total) {
        total = {mode: row.mode, map: row.map, sessions: 0, seconds: 0};
        byMap.set(key, total);
      }
      total.sessions += row.sessions || 0;
      total.seconds += row.seconds || 0;
    }
    const mapList = get('map-list');
    mapList.replaceChildren();
    const ranked = Array.from(byMap.values()).sort((left, right) => right.sessions - left.sessions || right.seconds - left.seconds);
    for (const row of ranked.slice(0, 6)) {
      const card = element('article', 'map-card');
      const {figure, info} = mapGraphic(row, catalogue);
      const text = element('div', 'card-content');
      const metadata = element('p', 'data-line');
      metadata.append(element('span', '', `${value(row.sessions)} sessions`), element('span', '', duration(row.seconds)));
      if (info?.width && info.height) metadata.append(element('span', '', `${info.width} × ${info.height}`));
      text.append(element('span', 'card-mode', modeLabel(row.mode)), element('h3', '', row.map), metadata);
      card.append(figure, text);
      mapList.append(card);
    }
    if (!ranked.length) mapList.append(element('p', 'muted', 'No map sessions reported for this selection.'));
  }

  function table(columns, rows) {
    const scrollable = element('div', 'table-wrap');
    const table = element('table');
    const header = table.createTHead().insertRow();
    for (const col of columns) {
      const label = element('th', '', col);
      label.scope = 'col';
      header.append(label);
    }
    const body = table.createTBody();
    for (const row of rows) {
      const tr = body.insertRow();
      row.forEach((text, index) => {
        const cell = element(index ? 'td' : 'th', '', text);
        if (!index) cell.scope = 'row';
        tr.append(cell);
      });
    }
    scrollable.append(table);
    return scrollable;
  }

  function dayLabel(day) { return shortDate.format(new Date(`${day}T00:00:00Z`)); }

  function timeline(days) {
    const panel = element('section', 'chart-panel');
    const header = element('div', 'chart-header');
    const toggle = element('button', 'chart-toggle', 'Show play time');
    toggle.type = 'button';
    toggle.setAttribute('aria-pressed', 'false');
    const bars = element('div', 'timeline');
    bars.setAttribute('aria-hidden', 'true');
    const labels = element('div', 'timeline-dates');
    if (days.length) labels.append(element('span', '', dayLabel(days[0].date)), element('span', '', dayLabel(days.at(-1).date)));
    const details = element('details');
    details.append(element('summary', '', 'Daily totals table'));
    details.append(table(['Day', 'Match starts', 'Time played'], days.map(day => [dayLabel(day.date), value(day.starts), duration(day.seconds)])));
    const draw = showTime => {
      const measure = showTime ? 'seconds' : 'starts';
      const maximum = Math.max(1, ...days.map(day => day[measure]));
      bars.replaceChildren(...days.map(day => {
        const bar = element('div', 'timeline-bar');
        bar.style.setProperty('--amount', Math.min(100, day[measure] * 100 / maximum));
        bar.title = `${dayLabel(day.date)} · ${showTime ? duration(day[measure]) : `${value(day[measure])} starts`}`;
        return bar;
      }));
    };
    toggle.addEventListener('click', () => {
      const showTime = toggle.getAttribute('aria-pressed') !== 'true';
      toggle.setAttribute('aria-pressed', String(showTime));
      toggle.textContent = showTime ? 'Show match starts' : 'Show play time';
      draw(showTime);
    });
    header.append(element('h3', '', 'Daily activity'), toggle);
    panel.append(header, bars, labels, details);
    draw(false);
    return panel;
  }

  function modesChart(modes) {
    const panel = element('section', 'chart-panel');
    const lines = element('ul', 'mode-totals');
    const max = Math.max(1, ...modes.map(mode => mode.starts));
    const sorted = modes.slice().sort((left, right) => right.starts - left.starts);
    for (const mode of sorted) {
      const label = modeLabel(mode.mode);
      const li = element('li');
      const progress = element('progress');
      progress.max = max;
      progress.value = mode.starts;
      progress.setAttribute('aria-label', `${label} match starts`);
      li.append(element('span', '', label), progress, element('span', 'number', value(mode.starts)));
      lines.append(li);
    }
    panel.append(element('h3', '', 'Match starts by mode'), lines);
    return panel;
  }

  async function loadActivity() {
    activityRequest?.abort();
    const request = new AbortController();
    activityRequest = request;
    const container = get('activity-content');
    container.setAttribute('aria-busy', 'true');
    const params = new URLSearchParams({days: activeDays});
    if (activeMode) params.set('mode', activeMode);
    try {
      const [data, catalogue] = await Promise.all([fetchJson(`/api/players?${params}`, request.signal), maps]);
      if (request.signal.aborted) return;
      const totals = data.totals;
      const summary = activityTiles([
        ['Match starts', value(totals.starts)], ['Play time', duration(totals.seconds)],
        ['Finished sessions', value(totals.finished)], ['Left early', value(totals.left)],
      ]);
      const charts = element('div', 'chart-grid');
      charts.append(timeline(data.days), modesChart(data.modes));
      container.replaceChildren(summary, charts);
      rankedMaps(data.maps, catalogue);
    } catch (error) {
      if (request.signal.aborted) return;
      const status = element('div', 'status-panel');
      panel(status, 'Community activity is unavailable', 'The community totals could not be loaded.', loadActivity);
      container.replaceChildren(status);
      get('map-list').replaceChildren(element('p', 'muted', 'Map activity could not be loaded.'));
    } finally {
      if (!request.signal.aborted) container.setAttribute('aria-busy', 'false');
    }
  }

  function sideLabel(participant) {
    const name = participant.side === 'local' ? 'Reporting side' : participant.side === 'bot' ? 'AI side' : 'Other side';
    return Number.isInteger(participant.slot) ? `${name} · Slot ${participant.slot + 1}` : name;
  }

  function combatReport(participants) {
    const panel = element('section', 'panel');
    panel.append(element('h2', '', 'Combat and production'));
    const metrics = [
      ['unitKills', 'Unit kills'], ['unitsLost', 'Units lost'], ['structuresDestroyed', 'Buildings destroyed'],
      ['structuresLost', 'Buildings lost'], ['unitsBuilt', 'Units built'], ['structuresBuilt', 'Buildings built'],
    ].filter(([key]) => participants.some(participant => Number.isFinite(participant[key])));
    if (!metrics.length) {
      panel.append(element('p', 'intro', 'This report did not include combat counts.'));
      return panel;
    }
    const columns = ['Side', ...metrics.map(([, label]) => label)];
    panel.append(table(columns, participants.map(participant => [sideLabel(participant), ...metrics.map(([key]) => value(participant[key]))])));
    return panel;
  }

  function researchReport(participants, researchLabels) {
    const panel = element('section', 'panel');
    panel.append(element('h2', '', 'Completed research'));
    const groups = element('div', 'tech-groups');
    for (const participant of participants) {
      const named = (participant.researchCompleted || []).flatMap(id => Object.hasOwn(researchLabels, id) ? [researchLabels[id]] : []);
      const count = Number.isFinite(participant.researchCount) ? participant.researchCount : null;
      const total = Number.isFinite(participant.researchTotal) && participant.researchTotal > 0 ? participant.researchTotal : null;
      if (count === null && !named.length) continue;
      const text = count === null ? '' : total === null ? `${value(count)} topics completed`
        : `${value(count)} of ${value(total)} topics completed (${value(Math.round(count / total * 100))}%)`;
      const group = element('section');
      group.append(element('h3', '', sideLabel(participant)));
      if (text) group.append(element('p', '', text));
      if (named.length) {
        const tech = element('ul', 'tech-chips');
        tech.append(...named.map(name => element('li', '', name)));
        group.append(tech);
      }
      groups.append(group);
    }
    panel.append(groups.childElementCount ? groups : element('p', 'intro', 'This report did not include research.'));
    return panel;
  }

  function detailBackLink() {
    const back = element('a', 'detail-back', '← Recent battles');
    back.href = pageLink();
    return back;
  }

  async function loadBattle(battleId) {
    get('feed-view').hidden = true;
    const section = get('battle-view');
    section.hidden = false;
    const status = element('div', 'status-panel', 'Loading battle report…');
    status.setAttribute('role', 'status');
    section.replaceChildren(detailBackLink(), status);
    try {
      const params = new URLSearchParams({id: battleId});
      const [{battle, researchLabels = {}}, catalogue] = await Promise.all([fetchJson(`/players/battle.json?${params}`), maps]);
      const {figure, info} = mapGraphic(battle, catalogue);
      const head = element('div', 'detail-head');
      const copy = element('div');
      const title = element('h1', '', battle.map);
      title.id = 'battle-title';
      copy.append(element('p', 'eyebrow', battle.kind === 'multiplayer-report' ? 'Multiplayer report' : modeLabel(battle.mode)), title, resultBadge(battle));
      if (info?.width && info.height) {
        copy.append(element('p', 'map-note', `${info.width} × ${info.height}${info.players ? ` · ${info.players} start positions` : ''}`));
      }
      if (battle.kind === 'multiplayer-report') {
        copy.append(element('p', 'map-note', 'The result is from the reporting side. A multiplayer battle may have more than one report.'));
      }
      head.append(figure, copy);
      const stamped = matchTime(battle.reportedAt);
      const metrics = activityTiles([
        ['Reported', stamped.textContent], ['Simulation time', duration(battle.engineSeconds)],
        [battle.resumed ? 'Foreground time of this segment' : 'Foreground time', duration(battle.seconds)],
        ['Difficulty', difficulties.get(battle.difficulty) || '—'],
      ]);
      metrics.classList.add('detail-metrics');
      metrics.firstElementChild.lastElementChild.replaceChildren(stamped);
      const data = element('div', 'detail-data');
      data.append(combatReport(battle.participants), researchReport(battle.participants, researchLabels));
      section.replaceChildren(detailBackLink(), head, metrics, data);
      document.title = `${battle.map} · Battle Record · Warzone 2100 Android`;
    } catch (error) {
      panel(status, error.status === 404 ? 'Battle report not found' : 'Battle report is unavailable',
        'Return to recent battles to see the available reports.', error.status === 404 ? undefined : () => loadBattle(battleId));
      status.firstElementChild.id = 'battle-title';
    }
  }

  const detailId = query.get('battle');
  if (detailId) {
    loadBattle(detailId);
    return;
  }

  for (const [mode, label] of modes) {
    const option = element('option', '', label);
    option.value = mode;
    modeSelect.append(option);
  }
  modeSelect.value = activeMode;
  rangeSelect.value = activeDays;
  modeSelect.addEventListener('change', () => {
    activeMode = modeSelect.value;
    history.replaceState(null, '', pageLink());
    loadFeed();
    loadActivity();
  });
  rangeSelect.addEventListener('change', () => {
    activeDays = rangeSelect.value;
    history.replaceState(null, '', pageLink().split('#')[0] + '#community-activity');
    loadActivity();
  });
  more.addEventListener('click', () => loadFeed(true));
  loadFeed();
  loadActivity();
})();
