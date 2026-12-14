// Run from the repository root. Only Node built-ins are needed.
'use strict';
const fs = require('node:fs');
const zlib = require('node:zlib');
const assert = require('node:assert/strict');
const units = ['r4x4', ...Array.from({length: 16}, (_, i) => 'n' + String(i).padStart(2, '0'))];
const output = 'tmp/audit/window-report';
function lines(file) {
  const data = fs.readFileSync(file);
  const bytes = file.endsWith('.gz') ? zlib.gunzipSync(data) : data;
  return bytes.toString('utf8').replace(/^\uFEFF/, '').trimEnd().split(/\r?\n/);
}
const rows = file => lines(file).slice(1).map(row => row.split(','));
const write = (file, records) => fs.writeFileSync(output + '/' + file,
  records.map(x => Array.isArray(x) ? x.join(',') : x).join('\n') + '\n');

// The independent replay retained its original two raw roots. A new
// factor-enabled run has all files in one root. Copy only the factor tables.
if (process.argv[2] === '--stage') {
  assert.equal(process.argv.length, 3);
  assert(!fs.existsSync('tmp/release'), 'tmp/release already exists. Skip staging for two raw roots.');
  const parts = [];
  for (const unit of units) {
    const dir = unit === 'r4x4' ? 'full' : 'direct/chunk' + unit.slice(1);
    assert(lines('tmp/' + dir + '/summary.txt')[0].endsWith(' missing=0'), dir);
    const names = fs.readdirSync('tmp/' + dir).filter(n => /^factors-\d+\.csv$/.test(n));
    assert(names.length, 'no factor shards under tmp/' + dir);
    parts.push({dir, names});
  }
  fs.mkdirSync('tmp/release');
  for (const {dir, names} of parts) {
    fs.mkdirSync('tmp/release/' + dir, {recursive: true});
    for (const name of names) fs.copyFileSync('tmp/' + dir + '/' + name,
      'tmp/release/' + dir + '/' + name, fs.constants.COPYFILE_EXCL);
  }
  fs.mkdirSync('tmp/audit', {recursive: true});
  console.log('Staged 17 units from tmp/full and tmp/direct.');
  process.exit(0);
}
assert(process.argv.length >= 3, 'pass --stage or one or more disjoint window-unit logs');
const old = new Map(rows('audit/verified.csv').map(row => [row[0], row]));
const runs = new Map();
let header;
for (const file of process.argv.slice(2)) {
  const [head, ...records] = lines(file);
  if (header === undefined) header = head;
  assert.equal(head, header);
  for (const line of records) {
    const row = line.split(',');
    const key = row[0];
    assert(row.length === 32 && row.at(-1) === 'PASS', line);
    assert(units.includes(key) && !runs.has(key), 'unknown or repeated unit ' + key);
    const original = old.get(key);
    assert.equal(+row[2], +original[2]);
    assert.equal(+row[3], +original[3] + +original[4] + +original[5]);
    assert.equal(+row[4], +original[6]);
    assert.equal(+row[5], +original[7]);
    assert.deepEqual(row.slice(26, 30), original.slice(12, 16));
    runs.set(key, row);
  }
}
assert.equal(runs.size, units.length);
function larger(a, b) {
  for (let i = 0; i < a.length; ++i) if (a[i] !== b[i]) return a[i] > b[i];
  return false;
}
const near = new Map(), far = new Map();
const totals = [0, 0, 0, 0];
const finite = Array(7).fill(0); // E, N5, ..., N10
for (const key of units) {
  const unit = runs.get(key);
  const target = key === 'r4x4' ? far : near;
  const data = rows('tmp/audit/window-' + key + '.csv');
  assert.equal(data.length, +unit[2]);
  for (let j = 0; j < 4; ++j) totals[j] += +unit[j + 2];
  const best = Array(6).fill(null);
  for (const line of data) {
    const [mask, ...v] = line.map(Number);
    assert(!target.has(mask) && v.length === 18);
    const values = [];
    for (let j = 0; j < 6; ++j) {
      const p = v.slice(3 * j, 3 * j + 3);
      values.push(p);
      const candidate = [p[0], -mask, -p[1], -p[2]];
      if (!best[j] || larger(candidate, best[j])) best[j] = candidate;
    }
    target.set(mask, values);
  }
  for (let j = 0; j < 6; ++j) {
    const [value, mask, x, y] = best[j];
    assert.deepEqual(unit.slice(6 + 4 * j, 10 + 4 * j).map(Number), [value, -mask, -x, -y]);
  }
  finite[0] = Math.max(finite[0], +old.get(key)[8]);
}
assert.deepEqual(totals.slice(0, 3), [115712, 212036669, 3404660693189]);
assert.equal(near.size, 57856);
assert.equal(far.size, near.size);
const maxima = [['length', 'N', 'mask', 'bx', 'by']];
const merged = new Map();
for (const [m, values] of near) {
  const other = far.get(m);
  assert(other);
  merged.set(m, values.map((p, j) => larger(p, other[j]) ? p : other[j]));
}
for (let j = 0; j < 6; ++j) {
  let best;
  for (const [m, values] of merged) {
    const [value, x, y] = values[j];
    if (!best || value > best[0] || (value === best[0] && m < best[1])) best = [value, m, x, y];
  }
  finite[j + 1] = best[0];
  assert(Math.max(Math.abs(best[2]), Math.abs(best[3])) <= 92);
  maxima.push([j + 5, ...best]);
}
const seen = new Set();
for (const [group, mask, ...values] of rows('data/windows.csv.gz')) {
  if (group !== '4x4') continue;
  const m = Number(mask);
  assert(!seen.has(m));
  seen.add(m);
  assert.deepEqual(values.map(Number), merged.get(m).flat(), 'export mismatch for ' + mask);
}
assert.equal(seen.size, near.size);
const entries = rows('data/maxima.csv').filter(row => row[0] === '4x4');
assert.deepEqual(entries.map(a => a.slice(1).map(Number)), maxima.slice(1));

// Inactive seeds have the blank stream. Check it by direct substring tests.
const blank = lines('counts/blank.txt').join('');
assert.equal(blank.length, 10081);
const cycle = blank.slice(9977).repeat(2);
for (let r = 5; r <= 10; ++r) {
  let n = 0;
  for (let i = 0; i < 9977; ++i) n += !cycle.includes(blank.slice(i, i + r));
  assert(n < finite[r - 4]);
}

// Component 0 is onset. Components 1..6 count illegal windows of lengths 5..10.
const growth = rows('tmp/audit/window-growth.csv').map(row => {
  const [mask, x, y, k, c, E, delay, ...v] = row.map(Number);
  return {mask, x, y, k, c, base: [E, ...v.slice(0, 6)], gain: [delay, ...v.slice(6)]};
});
const positive = rows('data/exceptional-branches.csv')
  .filter(r => r[0] === '4x4').map(r => r.slice(1).map(Number));
assert.equal(growth.length, 27);
assert.equal(positive.length, 27);
for (const b of growth) {
  const i = positive.findIndex(v => v[0] === b.mask && v[1] === b.x && v[2] === b.y);
  assert(i >= 0);
  const [v] = positive.splice(i, 1);
  assert.deepEqual([b.k, b.c, b.base[0], b.gain[0], b.base[6], b.gain[6]],
    [v[13], v[8], v[3], v[9], v[5], v[10]]);
  assert.deepEqual(b.gain.slice(1), b.k === 1 ? [1, 7, 16, 24, 36, 47] : [63, 250, 521, 817, 1096, 1324]);
}
const radii = rows('tmp/full/radii.csv').map(a => a.map(Number));
const winner = growth.find(b => b.mask === 16952 && b.x === -164 && b.y === -135);
assert(winner && winner.k === 10);
const wide = radii.filter(v => v[0] === 10);
assert.equal(wide.length, 10);
assert.equal(new Set(wide.map(v => v[2])).size, 10);
function evaluate(b, R, previous = false) {
  const n = Math.floor((R - Math.max(Math.abs(b.x), Math.abs(b.y))) / (2 * b.k)) - Number(previous);
  assert(n >= 0);
  return b.base.map((z, j) => z + n * b.gain[j]);
}
const metrics = ['E', 'N5', 'N6', 'N7', 'N8', 'N9', 'N10'];
const margins = [['radius', 'bx', 'by', ...metrics, ...metrics.map(m => 'gap_' + m)]];
// All six finite witnesses are inside the box from R=92 onward.
// Before the crossover, check the entire finite range directly.
for (let R = 92; R < 1664; ++R) {
  const target = R < 164 ? finite : evaluate(winner, R);
  for (const b of growth) {
    if (Math.max(Math.abs(b.x), Math.abs(b.y)) > R) continue;
    const v = evaluate(b, R);
    for (let j = 1; j < metrics.length; ++j) assert(v[j] <= Math.max(finite[j], target[j]));
  }
}
for (let R = 864; R <= 1683; ++R) {
  const q = Math.floor((R - 164) / 20);
  const target = evaluate(winner, R);
  const rival = finite.slice();
  for (const [k, delay, s, E, m, x, y] of radii) {
    assert(s <= R && s === Math.max(Math.abs(x), Math.abs(y)));
    if (m === winner.mask && x === winner.x && y === winner.y) continue;
    assert(k === 0 || (20 % (2 * k) === 0 && delay * (10 / k) <= winner.gain[0]));
    const z = k === 0 ? E : E + delay * Math.floor((R - s) / (2 * k));
    rival[0] = Math.max(rival[0], z);
  }
  for (const b of growth) {
    const v = evaluate(b, R, b === winner);
    for (let i = 0; i < metrics.length; ++i) {
      assert(b.gain[i] * (10 / b.k) <= winner.gain[i]);
      rival[i] = Math.max(rival[i], v[i]);
    }
  }
  const gap = target.map((z, j) => z - rival[j]);
  assert(gap[0] > 0);
  if (R < 1663) continue;
  if (R === 1663) assert(gap[2] === -1 && rival[2] === finite[2]);
  else assert(gap.every(x => x > 0));
  margins.push([R, -164 - 20 * q, -135 - 20 * q, ...target, ...gap]);
}
fs.mkdirSync(output, {recursive: true});
write('window-units.csv', [header, ...units.map(name => runs.get(name))]);
write('window-maxima.csv', maxima);
write('window-margins.csv', margins);
write('window-growth.csv', lines('tmp/audit/window-growth.csv'));
console.log('PASS', {masks: near.size, placements: totals[1], steps: totals[2], replayed: totals[3]});
console.log('PASS all published 4x4 factor maxima, the finite radius checks and the 20-step comparison.');
