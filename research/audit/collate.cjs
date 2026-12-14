// Run from the project root. Combine complete CSV units, and independently
// require agreement with the aggregate lines in every census summary.
'use strict';
const fs = require('node:fs');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const groups = ['4x4', '1x12', '12x1', '2x6', '6x2', '3x5', '5x3'];
const expected = new Map();
for (const g of groups)
  expected.set('r' + g, g === '4x4' ? 'tmp/full' : 'tmp/slim/' + g + '-rays');
for (let i = 0; i < 16; ++i) {
  const j = String(i).padStart(2, '0');
  expected.set('n' + j, 'tmp/direct/chunk' + j);
}
for (const g of groups.slice(1)) expected.set('n' + g, 'tmp/slim/' + g + '-direct');

const lines = file => fs.readFileSync(file, 'utf8').replace(/^\uFEFF/, '').trimEnd().split(/\r?\n/);
const header = 'unit,threads,masks,near,extra,rays,S_plus_104_sum,replayed_steps,maxE,mE,xE,yE,' +
  'maxD,mD,xD,yD,radial_keys,delay,strip_visits,defect_increment,crossings,seconds,status';
const columns = header.split(',');
const actual = new Map();
for (const file of process.argv.slice(2)) {
  const [head, ...rows] = lines(file);
  assert.equal(head, header, file);
  for (const row of rows) {
    const fields = row.split(',');
    assert.equal(fields.length, columns.length, row);
    const unit = fields[0];
    assert(expected.has(unit) && !actual.has(unit), 'unexpected or duplicate unit ' + unit);
    actual.set(unit, row);
  }
}
const sum = {rayMasks: 0, nearMasks: 0, near: 0, extra: 0, rays: 0, S_plus_104_sum: 0, replayed_steps: 0, radial_keys: 0};
const hist = {delay: {}, strip_visits: {}, defect_increment: {}, crossings: {}};
const byGroup = {};
function choose(current, next) {
  if (!current) return next;
  for (let i = 0; i < current.length; ++i) {
    if (current[i] === next[i]) continue;
    const better = i === 0 ? next[i] > current[i] : next[i] < current[i];
    return better ? next : current;
  }
  return current;
}
const report = [header];
function addHist(line, target, count) {
  let total = 0;
  for (const item of line.split('|').filter(Boolean)) {
    assert(/^\d+=\d+$/.test(item));
    const [k, n] = item.split('=').map(Number);
    target[k] = (target[k] || 0) + n;
    total += n;
  }
  assert.equal(total, count);
}
for (const [unit, root] of expected) {
  assert(actual.has(unit), 'missing unit ' + unit);
  const row = actual.get(unit);
  const fields = row.split(',');
  const r = Object.fromEntries(columns.map((key, i) => [key, fields[i]]));
  assert.equal(r.status, 'PASS');
  for (const k of columns.slice(1, 17)) assert(Number.isSafeInteger(Number(r[k])));
  const summary = lines(root + '/summary.txt');
  assert.equal(summary[0], 'direct=' + (+r.near + +r.extra) + ' extra=' + r.extra +
    ' rays=' + r.rays + ' steps=' + r.S_plus_104_sum + ' missing=0', unit);
  function matchHistogram(line, name, observed) {
    assert(line.startsWith(name), unit);
    const data = line.slice(name.length).trim().replaceAll(':', '=').replace(/\s+/g, '|');
    assert.equal(data, observed, unit);
  }
  matchHistogram(summary[1], 'slopes:', r.delay);
  matchHistogram(summary[2], 'full strip visits:', r.strip_visits);
  const peaks = 'max E (base) ' + fields.slice(8, 12).join(',') +
    ' max N10 ' + fields.slice(12, 16).join(',') + ' same box ';
  assert(summary[3].startsWith(peaks), 'summary witness in ' + unit);
  const ray = unit[0] === 'r';
  assert(ray ? +r.near === 0 : +r.extra === 0 && +r.rays === 0);
  const group = /^n\d\d$/.test(unit) ? '4x4' : unit.slice(1);
  const box = byGroup[group] ??= {masks: 0, nearMasks: 0, near: 0, extra: 0, rays: 0, S_plus_104_sum: 0};
  box[ray ? 'masks' : 'nearMasks'] += +r.masks;
  for (const k of ['near', 'extra', 'rays', 'S_plus_104_sum']) box[k] += +r[k];
  box.maxE = choose(box.maxE, fields.slice(8, 12).map(Number));
  box.maxD = choose(box.maxD, fields.slice(12, 16).map(Number));
  sum[ray ? 'rayMasks' : 'nearMasks'] += +r.masks;
  for (const k of Object.keys(sum).slice(2)) sum[k] += +r[k];
  for (const k of Object.keys(hist)) addHist(r[k], hist[k], +r.rays);
  report.push(row);
}
assert.deepEqual([sum.rayMasks, sum.nearMasks, sum.near, sum.extra, sum.rays],
  [67766, 67766, 249776830, 3515, 2192517]);
assert.deepEqual(Object.keys(byGroup), groups);
for (const box of Object.values(byGroup)) {
  assert.equal(box.masks, box.nearMasks);
  delete box.nearMasks;
}
sum.cases = sum.near + sum.extra + sum.rays;
const dump = report.join('\n') + '\n';
const hash = data => crypto.createHash('sha256').update(data).digest('hex');
process.stdout.write(dump);
console.error(JSON.stringify({
  status: 'PASS',
  units: expected.size,
  ...sum, ...hist, byGroup,
  checkCppSHA256: hash(fs.readFileSync('audit/check.cpp')),
  canonicalCsvSHA256: hash(dump)
}, null, 2));
