(() => {
  'use strict';

  const isPrivate = document.body.dataset.dashboard === 'stats';
  const endpoint = isPrivate ? '/stats/data.json' : '/api/players';
  const modes = {
    campaign: 'Campaign', 'quick-towers': 'Tower Rush', ffa: 'Single Player',
    towers: 'Tower Defence', 'maze-escort': 'Tower Run', challenge: 'Challenge',
    maps: 'Maps', survival: 'Survival', 'crystal-skirmish': 'Crystal Skirmish',
    duel: '1v1 Duel', multiplayer: 'Multiplayer',
  };
  const resultLabels = {win: 'Win', loss: 'Loss', draw: 'Draw', finished: 'Finished', left: 'Left early'};
  const count = new Intl.NumberFormat('en-GB');
  const dateShort = new Intl.DateTimeFormat('en-GB', {day: 'numeric', month: 'short', timeZone: 'UTC'});
  const dateLong = new Intl.DateTimeFormat('en-GB', {day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC'});
  const timestamp = new Intl.DateTimeFormat('en-GB', {day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', timeZone: 'UTC'});
  const number = value => value == null ? '—' : count.format(value);
  const day = value => new Date(value + 'T00:00:00Z');
  const duration = value => {
    if (value == null) return '—';
    const hours = Math.floor(value / 3600);
    const minutes = Math.floor(value / 60) % 60;
    return hours ? hours + 'h ' + minutes + 'm' : minutes + 'm ' + value % 60 + 's';
  };

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text != null) node.textContent = text;
    return node;
  }

  function cell(tag, text, numeric = false) {
    const node = el(tag, numeric ? 'num' : '', text);
    if (tag === 'th') node.scope = 'row';
    return node;
  }

  function heading(title, copy, action) {
    const head = el('header', 'panel-head');
    const text = el('div');
    text.append(el('h2', '', title));
    if (copy) text.append(el('p', '', copy));
    head.append(text);
    if (action) head.append(action);
    return head;
  }

  function table(headers) {
    const wrapper = el('div', 'table-wrap');
    wrapper.tabIndex = 0;
    wrapper.setAttribute('role', 'region');
    wrapper.setAttribute('aria-label', headers[0] + ' table');
    const sheet = el('table');
    const header = sheet.createTHead().insertRow();
    for (const [name, numeric] of headers) {
      const label = cell('th', name, numeric);
      label.scope = 'col';
      header.append(label);
    }
    const body = sheet.createTBody();
    wrapper.append(sheet);
    return {wrapper, body};
  }

  function select(name, label, options) {
    const field = el('label', '', label);
    const control = el('select');
    control.name = name;
    for (const [value, text] of options) {
      const option = el('option', '', text);
      option.value = value;
      control.append(option);
    }
    field.append(control);
    return [field, control];
  }

  const dashboard = document.querySelector('#dashboard');
  const filters = el('form', 'filters');
  const fields = el('div', 'filter-fields');
  const [rangeField, range] = select('days', 'Date range', [
    ['1', 'One day'], ['7', '7 days'], ['30', '30 days'], ['90', '90 days'],
  ]);
  const [modeField, mode] = select('mode', 'Game mode', [['', 'All modes'], ...Object.entries(modes)]);
  const dateField = el('label', '', 'Ending on (UTC)');
  const endDate = el('input');
  const today = new Date().toISOString().slice(0, 10);
  endDate.type = 'date';
  endDate.name = 'date';
  endDate.max = today;
  endDate.required = true;
  dateField.append(endDate);
  const submit = el('button', '', 'Apply');
  submit.type = 'submit';
  fields.append(rangeField, modeField);
  if (isPrivate) fields.append(dateField);
  const updated = el('p', 'updated');
  updated.setAttribute('role', 'status');
  filters.append(fields, updated);
  if (isPrivate) fields.append(submit);
  const notice = el('p', 'notice');
  notice.setAttribute('role', 'status');
  const results = el('div');
  dashboard.append(filters, notice, results);

  function syncFields() {
    const params = new URLSearchParams(location.search);
    const days = params.get('days');
    range.value = ['1', '7', '30', '90'].includes(days) ? days : isPrivate && params.has('date') ? '1' : '30';
    const wanted = params.get('mode');
    mode.value = Object.hasOwn(modes, wanted) ? wanted : '';
    endDate.value = params.get('date') || today;
    if (!endDate.value || endDate.value > today) endDate.value = today;
  }

  function applyFilters() {
    const params = new URLSearchParams({days: range.value});
    if (mode.value) params.set('mode', mode.value);
    if (isPrivate && endDate.value !== today) params.set('date', endDate.value);
    history.pushState(null, '', location.pathname + '?' + params);
    load();
  }

  filters.addEventListener('submit', event => {
    event.preventDefault();
    applyFilters();
  });
  if (!isPrivate) fields.addEventListener('change', applyFilters);
  window.addEventListener('popstate', () => { syncFields(); load(); });

  function tiles(metrics) {
    const wrap = el('dl', 'metrics');
    const items = [
      ['Match starts', number(metrics.starts), 'New play sessions'],
      ['Play time', duration(metrics.seconds), 'Reported foreground time'],
      ['Completed', number(metrics.finished), 'Reports that reached a result'],
      ['Left early', number(metrics.left), 'Reports that ended before a result'],
    ];
    if (isPrivate) items.push(
      ['Wins', number(metrics.wins), 'Local player result', 'win'],
      ['Losses', number(metrics.losses), 'Local player result', 'loss'],
      ['Local unit kills', number(metrics.localUnitKills), 'Across reports with combat data'],
      ['Bot unit kills', number(metrics.botUnitKills), 'Across reports with bot combat data'],
    );
    for (const [label, value, description, tone] of items) {
      const card = el('div', 'metric');
      const detail = el('dd');
      const total = el('strong', '', value);
      if (tone) total.dataset.tone = tone;
      detail.append(total, el('small', '', description));
      card.append(el('dt', '', label), detail);
      wrap.append(card);
    }
    return wrap;
  }

  let chartObserver;
  function activity(days) {
    const panel = el('section', 'panel');
    const controls = el('div', 'chart-toggle');
    const canvas = el('canvas');
    canvas.setAttribute('aria-label', 'Daily activity chart. Daily values are available in the table below.');
    canvas.setAttribute('role', 'img');
    const value = el('p', 'chart-value');
    const chart = el('div', 'chart');
    chart.append(canvas, value);
    let field = 'starts';
    let graph = null;
    let selected = -1;

    function draw() {
      const {width, height} = canvas.getBoundingClientRect();
      if (!width || !height) return;
      const ratio = Math.min(devicePixelRatio || 1, 2);
      const context = canvas.getContext('2d');
      if (!context) return;
      canvas.width = Math.round(width * ratio);
      canvas.height = Math.round(height * ratio);
      context.scale(ratio, ratio);
      context.font = '11px "Segoe UI", sans-serif';
      const values = days.map(row => row[field] || 0);
      const peak = Math.max(1, ...values);
      const tick = Math.max(1, Math.ceil(peak / 4));
      const max = tick * 4;
      const labels = [0, 1, 2, 3, 4].map(step =>
        field === 'seconds' ? duration(step * tick) : number(step * tick));
      const left = Math.max(...labels.map(label => context.measureText(label).width)) + 14;
      const bottom = height - 27;
      const top = 12;
      const size = (width - left - 12) / days.length;
      graph = {left, size};
      for (const [index, label] of labels.entries()) {
        const y = bottom - (bottom - top) * index / 4;
        context.fillStyle = '#aeb8c0';
        context.fillText(label, 1, y + 3);
        context.strokeStyle = '#303840';
        context.beginPath();
        context.moveTo(left, y + .5);
        context.lineTo(width - 4, y + .5);
        context.stroke();
      }
      const barWidth = Math.min(size * .71, 38);
      const fill = context.createLinearGradient(0, top, 0, bottom);
      fill.addColorStop(0, '#f1c487');
      fill.addColorStop(1, '#997241');
      for (const [index, amount] of values.entries()) {
        if (!amount) continue;
        const x = left + size * (index + .5) - barWidth / 2;
        const barHeight = Math.max(2, amount / max * (bottom - top));
        context.fillStyle = index === selected ? '#ffe0aa' : fill;
        context.fillRect(x, bottom - barHeight, barWidth, barHeight);
      }
      const step = Math.max(1, Math.ceil(days.length / Math.max(1, Math.floor((width - left) / 72))));
      for (let index = 0; index < days.length; index += step) {
        const label = dateShort.format(day(days[index].date));
        const x = left + size * (index + .5) - context.measureText(label).width / 2;
        context.fillStyle = '#aeb8c0';
        context.fillText(label, Math.min(width - 54, Math.max(left, x)), height - 6);
      }
    }

    for (const [key, label] of [['starts', 'Starts'], ['seconds', 'Play time']]) {
      const button = el('button', '', label);
      button.type = 'button';
      button.setAttribute('aria-pressed', key === field);
      button.addEventListener('click', () => {
        field = key;
        for (const other of controls.children) other.setAttribute('aria-pressed', other === button);
        selected = -1;
        value.textContent = '';
        draw();
      });
      controls.append(button);
    }
    canvas.addEventListener('pointermove', event => {
      if (!graph) return;
      const x = event.clientX - canvas.getBoundingClientRect().left;
      const index = Math.floor((x - graph.left) / graph.size);
      const row = days[index];
      if (!row || index === selected) return;
      selected = index;
      const measurement = field === 'seconds' ? duration(row.seconds) : number(row.starts) + ' starts';
      value.textContent = dateShort.format(day(row.date)) + ' · ' + measurement;
      draw();
    });
    canvas.addEventListener('pointerleave', () => {
      if (selected < 0) return;
      selected = -1;
      value.textContent = '';
      draw();
    });

    const alternative = el('details', 'table-alternative');
    alternative.append(el('summary', '', 'View daily values'));
    const daily = table([['Date'], ['Match starts', true], ['Play time', true]]);
    for (const row of days) daily.body.insertRow().append(
      cell('th', dateLong.format(day(row.date))), cell('td', number(row.starts), true),
      cell('td', duration(row.seconds), true),
    );
    alternative.append(daily.wrapper);
    panel.append(heading('Daily activity', 'Reported by UTC date', controls), chart, alternative);
    chartObserver = new ResizeObserver(draw);
    chartObserver.observe(canvas);
    return panel;
  }

  function modeChart(rows) {
    const panel = el('section', 'panel');
    const peak = Math.max(1, ...rows.map(row => row.starts));
    const chart = el('ul', 'mode-chart');
    for (const row of [...rows].sort((a, b) => b.starts - a.starts)) {
      const item = el('li');
      const button = el('button');
      button.type = 'button';
      button.setAttribute('aria-label', row.label + ', ' + number(row.starts) + ' starts. Filter by this mode.');
      const progress = el('progress');
      progress.setAttribute('aria-hidden', 'true');
      progress.value = row.starts;
      progress.max = peak;
      button.append(el('span', '', row.label), progress, el('span', '', number(row.starts)));
      button.addEventListener('click', () => {
        if (row.mode === mode.value) return;
        mode.value = row.mode;
        applyFilters();
        mode.focus();
      });
      item.append(button);
      chart.append(item);
    }
    panel.append(heading('Game modes', 'Starts by game mode'), chart);
    return panel;
  }

  function outcomes(metrics) {
    const pair = el('div', 'detail-grid');
    const result = el('section', 'panel');
    const body = el('div', 'outcomes');
    const track = el('div', 'outcome-track');
    track.setAttribute('aria-hidden', 'true');
    const legend = el('ul', 'legend');
    for (const [label, field, color] of [
      ['Wins', 'wins', '#88c9ac'], ['Losses', 'losses', '#eda897'], ['Draws', 'draws', '#9db5cf'],
      ['Completed, outcome unknown', 'finishedUnknown', '#c3a16e'], ['Left early', 'left', '#71808f'],
    ]) {
      const total = metrics[field];
      if (total > 0) {
        const part = el('span');
        part.style.flexGrow = total;
        part.style.backgroundColor = color;
        track.append(part);
      }
      const item = el('li');
      const chip = el('span');
      chip.style.backgroundColor = color;
      item.append(chip, label + ' ', el('b', '', number(total)));
      legend.append(item);
    }
    body.append(track, legend);
    result.append(heading('Reported outcomes', 'Older app reports only recorded completion or early exit.'), body);
    pair.append(result);
    const coverage = el('section', 'panel');
    const coverageBody = el('div', 'coverage');
    for (const [label, field] of [['Detailed reports', 'detailed'], ['With combat data', 'combatReports'],
      ['With research data', 'researchReports'], ['All session reports', 'sessions']]) {
      const item = el('div', '', label);
      item.append(el('b', '', number(metrics[field])));
      coverageBody.append(item);
    }
    coverage.append(heading('Data coverage', 'Newer builds can include combat and research when the game supplies them.'), coverageBody);
    pair.append(coverage);
    return pair;
  }

  function mapsSection(maps, mapCount) {
    const panel = el('section', 'panel table-panel');
    const search = el('input');
    search.type = 'search';
    search.placeholder = 'Find a map';
    search.setAttribute('aria-label', 'Find a map');
    const tools = el('div', 'table-tools');
    tools.append(search);
    const headers = [['Map'], ['Mode'], ['Difficulty'], ['Sessions', true],
      ['Completed', true], ['Play time', true], ['Avg. time', true]];
    if (isPrivate) headers.splice(5, 0, ['Wins', true], ['Losses', true]);
    const reports = table(headers);
    const empty = el('p', 'empty');

    function showRows() {
      const query = search.value.trim().toLowerCase();
      const subset = maps.filter(row => (row.map + ' ' + modes[row.mode]).toLowerCase().includes(query));
      reports.body.replaceChildren();
      for (const row of subset) {
        const values = [cell('th', row.map), cell('td', modes[row.mode]), cell('td', row.difficulty),
          cell('td', number(row.sessions), true), cell('td', number(row.finished), true)];
        if (isPrivate) values.push(cell('td', number(row.wins), true), cell('td', number(row.losses), true));
        values.push(cell('td', duration(row.seconds), true),
          cell('td', duration(row.sessions ? Math.floor(row.seconds / row.sessions) : null), true));
        reports.body.insertRow().append(...values);
      }
      empty.textContent = maps.length ? 'No matching maps.' : 'No map reports for these filters.';
      empty.hidden = subset.length > 0;
      reports.wrapper.hidden = !subset.length;
    }

    const copy = mapCount > maps.length ? 'Showing the ' + maps.length + ' maps with the most reports.'
      : 'Maps ranked by the number of session reports.';
    panel.append(heading('Maps played', copy, tools), reports.wrapper, empty);
    search.addEventListener('input', showRows);
    showRows();
    return panel;
  }

  function participantName(player) {
    const label = {local: 'Local player', bot: 'Bot', human: 'Other player'}[player.side] || 'Participant';
    return label + ' · slot ' + player.slot;
  }

  function matchDetails(match) {
    const node = el('details');
    const summary = el('summary');
    const title = el('span', 'match-main', match.map);
    title.append(el('small', '', [modes[match.mode], match.difficulty, match.resumed ? 'Resumed' : ''].filter(Boolean).join(' · ')));
    const readableDate = timestamp.format(new Date(match.endedAt));
    summary.append(title, el('span', 'result-' + match.result, resultLabels[match.result] || match.result),
      el('span', 'match-length', duration(match.seconds)), el('time', 'match-time', readableDate + ' UTC'));
    const body = el('div', 'match-body');
    const meta = [readableDate + ' UTC', 'Foreground ' + duration(match.seconds)];
    if (match.engineSeconds != null) meta.push('Simulation ' + duration(match.engineSeconds));
    if (match.appVersion) meta.push('App ' + match.appVersion);
    if (match.distribution) meta.push(match.distribution);
    body.append(el('p', 'match-source', meta.join(' · ')));
    if (match.participants.length) {
      const participants = table([['Participant'], ['Unit kills', true], ['Units lost', true],
        ['Units built', true], ['Buildings destroyed', true], ['Buildings lost', true], ['Research', true]]);
      for (const player of match.participants) {
        const topics = player.researchCompleted;
        const observed = player.researchCount ?? topics?.length;
        const rate = player.researchTotal > 0 && observed != null
          ? observed + '/' + player.researchTotal + ' (' + Math.round(observed / player.researchTotal * 100) + '%)'
          : number(observed);
        participants.body.insertRow().append(cell('th', participantName(player)),
          cell('td', number(player.unitKills), true), cell('td', number(player.unitsLost), true),
          cell('td', number(player.unitsBuilt), true),
          cell('td', number(player.structuresDestroyed), true), cell('td', number(player.structuresLost), true),
          cell('td', rate, true));
      }
      body.append(participants.wrapper);
      for (const player of match.participants) {
        if (!player.researchCompleted?.length) continue;
        const topics = el('p', 'topics');
        topics.append(el('b', '', participantName(player)), ' · ' + player.researchCompleted.join(', '));
        body.append(topics);
      }
    } else body.append(el('p', 'empty', 'This report has no participant combat or research detail.'));
    node.append(summary, body);
    return node;
  }

  function matchReports(matches) {
    const panel = el('section', 'panel');
    const list = el('div', 'match-list');
    for (const match of matches) list.append(matchDetails(match));
    if (!matches.length) list.append(el('p', 'empty', 'No detailed reports for these filters.'));
    panel.append(heading('Recent match reports', 'Up to 50 reports, newest first. Open a row for participant detail.'), list);
    return panel;
  }

  let controller;
  async function load() {
    controller?.abort();
    const request = new AbortController();
    controller = request;
    const params = new URLSearchParams({days: range.value});
    if (mode.value) params.set('mode', mode.value);
    if (isPrivate) params.set('date', endDate.value);
    notice.textContent = 'Loading activity…';
    notice.hidden = false;
    results.setAttribute('aria-busy', 'true');
    try {
      const response = await fetch(endpoint + '?' + params, {signal: request.signal});
      if (!response.ok) throw new Error('HTTP ' + response.status);
      const data = await response.json();
      if (request.signal.aborted) return;
      chartObserver?.disconnect();
      const overview = el('div', 'overview');
      overview.append(activity(data.days), modeChart(data.modes));
      const content = [tiles(data.totals), overview];
      if (isPrivate) content.push(outcomes(data.totals));
      content.push(mapsSection(data.maps, data.mapCount));
      if (isPrivate) content.push(matchReports(data.matches));
      results.replaceChildren(...content);
      const from = dateShort.format(day(data.from));
      const to = dateLong.format(day(data.to));
      document.querySelector('#period').textContent = (data.from === data.to ? to : from + ' – ' + to) + ' · UTC';
      updated.textContent = 'Updated ' + timestamp.format(new Date(data.generatedAt)) + ' UTC';
      notice.hidden = true;
    } catch (error) {
      if (request.signal.aborted) return;
      notice.textContent = 'Activity could not be loaded. Refresh to try again.';
    } finally {
      if (!request.signal.aborted) results.removeAttribute('aria-busy');
    }
  }

  syncFields();
  load();
})();
