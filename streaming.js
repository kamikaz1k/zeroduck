(() => {
  'use strict';
  // Per-file counts for the ten actual winners. The tenth-place pair in
  // each file determines which contributions survive the shortcut, even
  // on ties. The shortcut's leaders come from reranking all 49 shortlists.
  const parts = [
    {id: 49981, counts: [1,1,0,2,1,1,1,2,0,2,0,1,0,3,0,0,2,1,3,2,4,2,0,2,2,0,0,1,0,2,0,2,0,0,1,4,1,3,0,0,1,2,3,0,0,1,1,1,1]},
    {id: 40724, counts: [2,0,0,3,0,1,2,1,1,1,3,2,0,0,3,0,3,1,2,3,0,0,3,2,0,0,1,0,2,0,1,2,1,1,0,2,0,0,0,2,2,2,2,0,1,1,2,1,0]},
    {id: 121664, counts: [1,3,4,1,0,0,0,0,2,2,4,2,0,0,2,0,1,0,0,4,0,0,0,0,0,3,1,2,0,1,1,2,1,0,1,2,1,2,4,0,1,2,1,2,2,0,1,0,0]},
    {id: 166553, counts: [0,0,2,2,3,1,2,0,1,1,0,0,0,0,1,3,2,2,2,1,1,1,1,2,1,1,0,3,2,1,2,0,3,1,2,0,2,1,0,0,2,1,0,0,2,2,1,1,0]},
    {id: 97809, counts: [0,0,0,1,0,3,1,1,2,0,3,3,0,0,1,1,3,1,1,1,1,2,3,2,3,0,1,1,0,1,1,1,0,2,2,2,1,0,0,1,0,1,1,0,2,2,0,2,1]},
    {id: 131873, counts: [0,0,0,0,0,0,0,1,1,6,1,0,3,2,0,3,0,2,1,1,1,0,2,1,1,0,0,0,0,1,1,0,2,2,4,0,2,0,1,1,1,3,2,1,1,2,1,1,3]},
    {id: 164107, counts: [0,4,2,0,0,0,0,1,1,0,0,2,2,3,1,2,3,1,0,0,1,2,0,1,1,2,3,0,0,0,0,1,0,1,0,2,0,1,2,1,2,1,1,5,2,2,0,1,1]},
    {id: 180518, counts: [0,2,2,2,1,1,1,0,0,4,1,1,1,1,2,0,2,0,0,0,0,1,1,0,0,1,4,0,0,1,2,5,1,0,1,2,5,0,0,1,1,0,1,3,0,2,1,1,0]},
    {id: 60206, counts: [1,2,2,1,1,1,1,0,0,1,0,1,0,0,3,1,2,3,3,0,0,1,0,1,2,0,0,1,0,1,0,0,2,1,1,1,1,4,1,0,1,2,0,2,0,2,0,6,1]},
    {id: 61547, counts: [0,1,0,1,1,0,2,2,6,1,0,1,0,0,2,1,2,1,1,0,0,0,1,1,2,2,1,0,0,2,1,1,1,1,3,0,2,2,3,1,1,1,0,1,1,1,1,2,0]}
  ];
  const tenth = [
    [4445,5], [2396,5], [151074,6], [16261,5], [138888,6], [12383,5], [4940,5],
    [148806,6], [105000,6], [167628,6], [162617,6], [195196,6], [7550,5], [154573,6],
    [156297,6], [199724,6], [183342,6], [16973,5], [2151,5], [9810,5], [2159,5],
    [124,5], [22928,5], [22703,5], [8216,5], [4762,5], [697,5], [10856,5],
    [173331,6], [162263,6], [179346,6], [9991,5], [8530,5], [183542,6], [185420,6],
    [14562,5], [178053,6], [198208,6], [12232,5], [1111,5], [12780,5], [149426,6],
    [17382,5], [7246,5], [5294,5], [124110,6], [1686,5], [172716,6], [33752,5]
  ];
  const early = [[22261,9],[15693,8],[3839,7],[16644,7],[18263,7],[24206,7],[34802,7],[36625,7],[46917,7],[65057,7]];

  // benchmarks/results/stream/summary.csv · parts-z* on 49 SF1 files
  const trials = {
    4096: {ms: 799.988, kib: 2472, bytes: 183533656, runs: 1451, passes: 6, groups: 200000},
    32768: {ms: 576.316, kib: 3896, bytes: 139023560, runs: 168, passes: 4, groups: 200000},
    131072: {ms: 448.917, kib: 8436, bytes: 72007704, runs: 29, passes: 3, groups: 200000}
  };
  const $ = id => document.getElementById(id);
  const put = (id, s) => { $(id).textContent = s; };
  const fmt = n => n.toLocaleString('en-US');
  const sum = a => a.reduce((x, y) => x + y, 0);
  const all = parts.map(p => [p.id, sum(p.counts)]);
  const options = [...document.querySelectorAll('[data-local]')];
  const files = [];
  const fileName = i => String(i).padStart(2, '0') + '.parquet';
  let local = false, focus = 0;

  function state(i) {
    const {id, counts} = parts[+$('part').value];
    const [cutID, cutoff] = tenth[i];
    const count = counts[i];
    const qualifies = count > cutoff || (count === cutoff && id <= cutID);
    return {id, count, cutID, cutoff, qualifies, dropped: local && count && !qualifies};
  }

  function inspect(i, moveFocus) {
    files[focus].tabIndex = -1;
    files[focus].setAttribute('aria-pressed', 'false');
    focus = i;
    const b = files[i];
    b.tabIndex = 0;
    b.setAttribute('aria-pressed', 'true');
    if (moveFocus) b.focus();
    const {count,cutID,cutoff,qualifies} = state(i);
    const amount = count === 1 ? '1 row' : count + ' rows';
    const tie = count === cutoff ? ' (part ' + fmt(cutID) + ')' : '';
    const place = qualifies ? 'This part qualifies.' : 'This part falls short.';
    put('detail', fileName(i) + ' · ' + amount + ' for this part. Tenth place had ' +
        cutoff + ' rows' + tie + '.' + (count ? ' ' + place : ''));
  }

  function render(reset) {
    const {id, counts} = parts[+$('part').value];
    const results = local ? early : all;
    const total = sum(counts);
    const present = counts.filter(Boolean).length;
    let kept = 0, shortlists = 0;
    files.forEach((b, i) => {
      const {count, dropped, qualifies} = state(i);
      if (qualifies) shortlists++;
      const label = !count ? 'absent' : dropped ? 'dropped' : 'kept';
      b.className = label;
      b.textContent = count || '·';
      b.setAttribute('aria-label', fileName(i) + ', ' + count +
        (count === 1 ? ' row, ' : ' rows, ') + label);
      if (!dropped) kept += count;
    });
    options.forEach(b => b.setAttribute('aria-pressed', String(local === (b.dataset.local === 'true'))));
    put('tally', kept + ' / ' + total + ' rows');
    put('method', local ? 'Shortcut · rank before adding' : 'ZeroDuck · add before ranking');
    put('outcome', local ? (total - kept) + ' rows lost' : total + ' rows in ' + present + ' files');
    const best = Math.max(...counts), lowest = Math.min(...tenth.map(t => t[1]));
    const note = !kept ? 'No file kept this part.' : 'Only ' + kept + ' of its ' + total + ' rows survive.';
    const why = local ? note + ' Part ' + fmt(id) + ' drops out of the final top ten.' :
      'Part ' + fmt(id) + ' has at most ' + best + ' rows in any file. ' +
      (best < lowest ? 'Tenth place took at least ' + lowest + ' rows in every file.' :
      shortlists === 0 ? 'It missed every file’s top ten.' :
      'It made the top ten in ' + shortlists + (shortlists === 1 ? ' file.' : ' files.')) +
      ' Adding every count puts it at rank ' + (+$('part').value + 1) + ' overall.';
    put('why', why);
    $('leaders').replaceChildren();
    results.slice(0, 3).forEach(([key, n], i) => {
      const row = document.createElement('div');
      const label = document.createElement('span');
      const value = document.createElement('strong');
      row.className = 'lead';
      label.textContent = (i + 1) + '.  Part ' + fmt(key);
      value.textContent = n;
      row.append(label, value);
      $('leaders').append(row);
    });
    const hits = results.filter(([key]) => parts.some(p => p.id === key)).length;
    put('accuracy', hits + ' of 10 winners match the full DuckDB result.');
    $('replay').classList.toggle('shortcut', local);
    inspect(reset ? counts.indexOf(best) : focus, false);
  }

  parts.forEach((p, i) => $('part').add(new Option(fmt(p.id) + '  ·  #' + (i+1), i)));
  const arrows = {ArrowUp: -7, ArrowDown: 7, ArrowLeft: -1, ArrowRight: 1};
  tenth.forEach((_, i) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.tabIndex = -1;
    b.setAttribute('aria-pressed','false');
    b.addEventListener('click', () => inspect(i, false));
    b.addEventListener('keydown', e => {
      if (!(e.key in arrows)) return;
      e.preventDefault();
      const dest = i + arrows[e.key];
      if (files[dest]) inspect(dest, true);
    });
    files.push(b);
    $('tiles').append(b);
  });
  $('part').addEventListener('change', () => render(true));
  options.forEach(b => b.addEventListener('click', () => {
    local = b.dataset.local === 'true';
    render(false);
  }));

  const settings = [...document.querySelectorAll('[data-keys]')];
  const metrics = [
    ['Peak resident memory', 'kib', n => (n / 1024).toFixed(1) + ' MiB'],
    ['Peak scratch on disk', 'bytes', n => (n / 1048576).toFixed(1) + ' MiB'],
    ['Median elapsed time', 'ms', n => Math.round(n) + ' ms']
  ];
  // Merge up to eight sorted runs at once. Rank only after keys are unique.
  function stages(n) {
    const chain = [n];
    while (n > 1) chain.push(n = Math.ceil(n / 8));
    return chain.map(fmt).join(' → ');
  }
  function draw(keys) {
    const trial = trials[keys];
    settings.forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.keys === keys)));
    $('bars').replaceChildren();
    metrics.forEach(([name, field, format]) => {
      const row = document.createElement('div');
      const label = document.createElement('span');
      const value = document.createElement('b');
      const bar = document.createElement('i');
      row.className = 'meter ' + field;
      label.textContent = name;
      value.textContent = format(trial[field]);
      const max = Math.max(...Object.values(trials).map(t => t[field]));
      bar.style.setProperty('--ratio', trial[field] / max);
      row.append(label, value, bar);
      $('bars').append(row);
    });
    put('passes', fmt(trial.runs) + ' initial batches · ' + trial.passes + ' merge passes');
    $('runs').replaceChildren();
    for (const [title, n] of [['Add by part ID', trial.runs], ['Rank final counts', Math.ceil(trial.groups / keys)]]) {
      const label = document.createElement('span');
      const chain = document.createElement('code');
      label.textContent = title;
      chain.textContent = stages(n);
      $('runs').append(label, chain);
    }
    put('same', 'All ' + fmt(trial.groups) + ' counts matched DuckDB. Part 49,981 still wins with 57 rows.');
  }
  settings.forEach(b => b.addEventListener('click', () => draw(+b.dataset.keys)));
  render(true);
  draw(131072);
  $('replay').hidden = false;
  $('trial').hidden = false;
})();
