// Compare the public tables with the raw inputs accepted by check.cpp.
// No assumptions about the order or worker assignment of certificate rows.
'use strict';
const fs = require('node:fs');
const zlib = require('node:zlib');
const assert = require('node:assert/strict');
const results = JSON.parse(fs.readFileSync('data/results.json', 'utf8'));
const audited = JSON.parse(fs.readFileSync(process.argv[2] || 'audit/summary.json', 'utf8'));
assert.equal(audited.status, 'PASS');
function records(file) {
  const bytes = fs.readFileSync(file);
  const text = (file.endsWith('.gz') ? zlib.gunzipSync(bytes) : bytes).toString('utf8').trimEnd();
  const header = text.indexOf('\n');
  return header < 0 ? [] : text.substring(header + 1).split(/\r?\n/);
}
function shards(dir, kind) {
  return fs.readdirSync(dir).filter(s => s.startsWith(kind + '-') && s.endsWith('.csv'))
    .map(name => dir + '/' + name);
}
function improve(a, b, preferLargerWitness = false) {
  if (!a) return b;
  for (let i = 0; i < a.length; ++i) {
    if (a[i] === b[i]) continue;
    const larger = i === 0 || preferLargerWitness;
    return (larger ? a[i] > b[i] : a[i] < b[i]) ? a : b;
  }
  return a;
}
function aggregate(dirs) {
  const stats = new Map();
  for (const dir of dirs) {
    for (const file of shards(dir, 'stats')) {
      for (const line of records(file)) {
        const cols = line.split(',');
        const [m, direct, extra, rays, steps, missing, E, em, ex, ey, D, dm, dx, dy] = cols.map(Number);
        assert(!missing && !stats.has(m) && em === m && dm === m);
        const delays = {};
        for (const word of cols[14].trim().split(/\s+/).filter(Boolean)) {
          const [k, count] = word.split(':').map(Number);
          delays[k] = count;
        }
        stats.set(m, {direct, extra, rays, steps, E: [E, ex, ey], D: [D, dx, dy], delays});
      }
    }
  }
  return stats;
}
const branches = [];
const shapes = new Map();
const radius = new Map();
for (const [g, box] of Object.entries(audited.byGroup)) {
  const r = results[g];
  assert.deepEqual([r.shapes, r.direct, r.extra, r.branches, r.steps],
    [box.masks, box.near, box.extra, box.rays, box.S_plus_104_sum]);
  for (const key of ['E', 'D']) {
    const [peak, ...witness] = box['max' + key];
    assert.deepEqual(r['max_base_' + key], [peak, g, ...witness]);
  }
  const far = g === '4x4' ? 'tmp/full' : 'tmp/slim/' + g + '-rays';
  const near = g === '4x4' ?
    Array.from({length: 16}, (_, i) => 'tmp/direct/chunk' + String(i).padStart(2, '0')) :
    ['tmp/slim/' + g + '-direct'];
  for (const file of shards(far, 'rays')) {
    for (const line of records(file)) branches.push(g + ',' + line);
  }
  const remote = aggregate([far]);
  for (const [mask, d] of aggregate(near)) {
    const f = remote.get(mask);
    const ordinary = f.rays - (g === '4x4' && mask === 0x4238 ? 9 : 0);
    const delays = [104, 208, 220, 312, 416, 520, 624, 6912].map(k => f.delays[k] || 0);
    // The published shape table merges the two unit winners by maximizing
    // the whole tuple. Its secondary tie break differs from that of radii.
    const fields = [d.direct, f.extra, ordinary, f.rays, d.steps + f.steps, ...delays,
      ...improve(d.E, f.E, true), ...improve(d.D, f.D, true)];
    shapes.set(g + '/' + mask, fields);
    remote.delete(mask);
  }
  assert.equal(remote.size, 0);
  if (g === '4x4') {
    for (const dir of [far, ...near]) {
      for (const line of records(dir + '/radii.csv')) {
        const row = line.split(',').map(Number);
        if (row.length === 6) row.unshift(0);
        const key = row.slice(0, 3).join(',');
        radius.set(key, improve(radius.get(key), row.slice(3)));
      }
    }
  }
}
const published = records('data/branches.csv.gz').sort();
branches.sort();
assert.equal(branches.length, audited.rays);
assert.equal(branches.length, published.length);
for (let i = 0; i < branches.length; ++i) assert.equal(branches[i], published[i]);
const nShapes = shapes.size;
for (const line of records('data/shapes.csv.gz')) {
  const row = line.split(',');
  const key = row[0] + '/' + Number(row[1]);
  assert.deepEqual(row.slice(6).map(Number), shapes.get(key), key);
  shapes.delete(key);
}
assert.equal(shapes.size, 0);
assert.equal(nShapes, audited.nearMasks);
const nRadius = radius.size;
for (const line of records('data/radius.csv')) {
  const row = line.split(',');
  const key = row.slice(0, 3).join(',');
  assert.deepEqual(row.slice(3).map(Number), radius.get(key));
  radius.delete(key);
}
assert.equal(radius.size, 0);
console.log(JSON.stringify({
  status: 'PASS', branchRecords: published.length, shapeDynamicRows: nShapes,
  fourByFourRadiusMaxima: nRadius, groupSummaries: Object.keys(audited.byGroup).length
}, null, 2));
