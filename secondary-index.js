(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const put = (id, value) => { $(id).textContent = value; };

  // Each pair is one row, [feature_id, value_count]. The compaction only
  // repacks the rows of B and D. A and C keep their physical identities.
  const files = {
    A: [[[7, 2], [9, 3]], [[7, 4], [42, 8]], [[7, 6], [3, 2]], [[7, 1], [5, 5]]],
    B: [[[42, 3], [7, 9]], [[9, 4], [7, 2]], [[7, 5], [5, 1]], [[8, 4], [7, 2]]],
    C: [[[5, 7], [7, 8]], [[7, 3], [9, 6]], [[7, 1], [8, 9]], [[3, 6], [7, 5]]],
    D: [[[7, 5], [3, 2]], [[4, 3], [7, 2]], [[73, 6], [7, 1]], [[5, 6], [7, 2]]]
  };
  const {B, D} = files;
  files.E = [B[1].concat(D[2]), B[3].concat(D[0]), B[0].concat(D[3]), B[2].concat(D[1])];
  const versions = [null, 'ABC', 'ABCD', 'ACE'];
  const stages = [
    [1, 1, 'Three files, all indexed', 'The index tells us which groups to read. Choose Next to add a file.'],
    [2, 1, 'File D arrives', 'Iceberg now lists D, but the index only covers A, B and C. A reader on version 2 must check all of D.'],
    [2, 2, 'The index catches up', 'The writer adds the locations for D and reuses the work for A, B and C. The table itself hasn’t changed.'],
    [3, 2, 'Compaction replaces B and D', 'Iceberg now points to E, which contains the same rows in new groups. Ignore the old locations in B and D and check all of E.'],
    [3, 3, 'The new locations are ready', 'The writer publishes the map for E. A and C still use their original entries. Compaction changed locations without changing the totals.']
  ];
  const groupIDs = file => files[file].map((_, i) => file + (i + 1));
  const groups = version => [...versions[version]].flatMap(groupIDs);
  const rows = id => files[id[0]][Number(id[1]) - 1];

  // The demonstration keeps the logical posting list for each value.
  // The real writer encodes the same membership in blocks of bits.
  const indexes = versions.map((version, n) => {
    if (!version) return null;
    const index = new Map();
    for (const id of groups(n)) {
      for (const [key] of rows(id)) {
        if (!index.has(key)) index.set(key, new Set());
        index.get(key).add(id);
      }
    }
    return index;
  });

  function select(data, index, key) {
    const live = groups(data);
    const known = versions[index];
    const old = indexes[index].get(key) || new Set();
    const hits = live.filter(id => old.has(id));
    const scan = live.filter(id => !known.includes(id[0]));
    const retired = [...old].filter(id => !live.includes(id));
    return {live, hits, scan, retired, read: hits.concat(scan)};
  }

  function aggregate(ids, key) {
    let count = 0, sum = 0;
    for (const id of ids) {
      for (const [feature, value] of rows(id)) {
        if (feature === key) { count++; sum += value; }
      }
    }
    return {count, sum: count ? sum : 'NULL'};
  }

  const keys = [...$('keys').querySelectorAll('button')];
  const params = new URLSearchParams(location.search);
  let step = Number(params.get('step')) - 1;
  if (!Number.isInteger(step) || !stages[step]) step = 0;
  let key = Number(params.get('key'));
  if (!keys.some(b => Number(b.dataset.key) === key)) key = 42;

  function inspect(id, type) {
    for (const cell of $('groups').querySelectorAll('button')) {
      cell.setAttribute('aria-pressed', cell.textContent === id);
    }
    const explanation = {
      read: 'The index points here. Check each row.',
      scan: 'No entry we can trust yet. Check each row.',
      skip: 'The index rules this group out.'
    }[type];
    put('description', id + ' · ' + explanation);
    $('rows').replaceChildren();
    for (const [feature, value] of rows(id)) {
      const chip = document.createElement('span');
      chip.textContent = 'ID ' + feature + ' · count ' + value;
      if (feature === key) {
        chip.className = 'match';
        chip.textContent += ' ✓';
      }
      $('rows').append(chip);
    }
  }

  function drawGroups(data, plan) {
    $('groups').replaceChildren();
    const kind = id => plan.hits.includes(id) ? 'read' : plan.scan.includes(id) ? 'scan' : 'skip';
    const label = {read: 'Index hit', scan: 'Must scan', skip: 'Skip'};
    for (const file of versions[data]) {
      const row = document.createElement('div');
      row.className = 'file';
      const name = document.createElement('span');
      name.textContent = 'File ' + file;
      row.append(name);
      for (const id of groupIDs(file)) {
        const cell = document.createElement('button');
        const type = kind(id);
        cell.className = type;
        cell.textContent = id;
        cell.setAttribute('aria-label', 'Inspect ' + id + ' · ' + label[type]);
        cell.addEventListener('click', () => inspect(id, type));
        row.append(cell);
      }
      $('groups').append(row);
    }
    const chosen = plan.scan.find(id => rows(id).some(([k]) => k === key))
      || plan.scan[0] || plan.hits[0] || plan.live[0];
    inspect(chosen, kind(chosen));
  }

  function render() {
    const [data, index, title, change] = stages[step];
    const plan = select(data, index, key);
    const result = aggregate(plan.read, key);
    const reference = aggregate(plan.live, key);
    const original = aggregate(groups(1), key);
    for (const button of keys) button.setAttribute('aria-pressed', Number(button.dataset.key) === key);
    put('key', key);
    put('position', (step + 1) + ' of ' + stages.length);
    $('stage').value = step;
    $('stage').setAttribute('aria-valuetext', (step + 1) + ' of 5 · ' + title);
    $('prev').disabled = step === 0;
    const last = step === stages.length - 1;
    put('next', last ? 'Restart' : 'Next →');
    $('next').setAttribute('aria-label', last ? 'Restart' : 'Next step');
    put('title', title);
    put('change', change);
    drawGroups(data, plan);
    put('versions', 'Table v' + data + '  ·  Index v' + index);
    put('total', 'Read ' + plan.read.length + ' of ' + plan.live.length + ' groups');
    put('route', 'Live index hits for ID ' + key);
    put('hits', plan.hits.length ? plan.hits.join('  ') : 'None');
    const details = [];
    if (plan.retired.length) details.push('Discard old hits in ' + plan.retired.join(', ') + '.');
    if (plan.scan.length) details.push('Also read ' + plan.scan.length + ' groups in file ' + plan.scan[0][0] + ' until it’s indexed.');
    else if (!plan.hits.length) details.push('All files are covered. We can rule out this ID without downloading any data rows.');
    else if (plan.hits.length === plan.live.length) details.push('Every group might have a match. The index saves no reads here.');
    else details.push('Skip the other ' + (plan.live.length - plan.read.length) + ' groups. We can rule out this ID in each one.');
    put('plan', details.join(' '));
    put('count', result.count);
    put('sum', result.sum);
    put('brief', plan.read.length + ' of ' + plan.live.length + ' groups read · Count ' + result.count + ' · Sum ' + result.sum);
    put('check', result.count === reference.count && result.sum === reference.sum
      ? 'Checked against a full scan of this example.' : 'Mismatch with the full scan.');
    put('other', 'Count ' + original.count + ', sum ' + original.sum + '. It keeps using A, B and C until it releases that snapshot.');
    $('pin').hidden = step === 0;
    if (location.protocol === 'https:' || location.protocol === 'http:') {
      const url = new URL(location.href);
      url.searchParams.set('key', key);
      url.searchParams.set('step', step + 1);
      history.replaceState(null, '', url);
    }
  }

  for (const button of keys) button.addEventListener('click', () => {
    key = Number(button.dataset.key);
    render();
  });
  $('prev').addEventListener('click', () => { if (step) step--; render(); });
  $('next').addEventListener('click', () => { step = (step + 1) % stages.length; render(); });
  $('stage').addEventListener('input', event => { step = Number(event.target.value); render(); });
  function jump(id, value, target) {
    $(id).addEventListener('click', () => {
      key = value;
      step = target;
      render();
      keys.find(b => Number(b.dataset.key) === key).focus({preventScroll: true});
      $('choose').scrollIntoView({block: 'start'});
    });
  }
  jump('arrival', 73, 1);
  jump('rewrite', 42, 3);
  render();
  $('demo').hidden = false;
})();
