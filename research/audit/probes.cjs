// Negative controls on private copies of the small 3x5 job.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const {spawnSync} = require('node:child_process');
const assert = require('node:assert/strict');
const binary = process.platform === 'win32' ? 'check.exe' : 'check';
const exe = path.resolve('tmp/audit', binary);
const cwd = fs.mkdtempSync(path.resolve('tmp/audit/probe-'));
const rays = 'tmp/slim/3x5-rays';
const near = 'tmp/slim/3x5-direct';
for (const folder of [rays, near, 'counts/3x5']) {
  fs.mkdirSync(path.join(cwd, folder), {recursive: true});
  for (const name of fs.readdirSync(folder)) {
    if (!/^(anchors|by-mask|radii|stats-\d+|rays-\d+)\.csv$|^summary\.txt$/.test(name)) continue;
    fs.copyFileSync(path.resolve(folder, name), path.join(cwd, folder, name));
  }
}
let rejected = 0;
function run(label, reason, unit) {
  const out = spawnSync(exe, ['1', unit], {cwd, windowsHide: true, encoding: 'utf8'});
  if (out.error) throw out.error;
  const message = out.stderr.trim().split(/\r?\n/).at(-1);
  assert.equal(out.status, reason ? 1 : 0, label + ' returned ' + message);
  if (reason) {
    assert(message.startsWith('FAIL ') && message.includes(reason), label + ' returned ' + message);
    ++rejected;
  } else {
    assert(message.startsWith('PASS '), message);
  }
  console.log([unit, label, reason || 'clean', 'PASS'].join(','));
}
function probe(file, label, edit, reason, unit = 'r3x5') {
  const target = path.join(cwd, file);
  const original = fs.readFileSync(target, 'utf8');
  const lines = original.trimEnd().split(/\r?\n/);
  edit(lines);
  fs.writeFileSync(target, lines.join('\n') + '\n');
  try {
    run(label, reason, unit);
  } finally {
    fs.writeFileSync(target, original);
  }
}
function field(index, value) {
  return rows => {
    const cells = rows[1].split(',');
    cells[index] = value ?? (Number(cells[index]) + 1);
    rows[1] = cells.join(',');
  };
}
console.log('unit,probe,expected_check,status');
run('unmodified ray unit', '', 'r3x5');
run('unmodified near unit', '', 'n3x5');
const row = rays + '/rays-0.csv';
const status = rays + '/stats-0.csv';
const direct = near + '/stats-0.csv';
const labels = ['E', 'S', 'D', 'dx', 'dy', 'c', 'delay', 'extra', 'cross', 'all', 'k'];
for (const [i, label] of labels.entries()) {
  const reason = i < 5 ? 'ray E/S/D/drift' : i === 5 ? 'nonidentical crossing words' :
    i < 10 ? 'cut statistics' : 'ray width or height';
  probe(row, label, field(i + 3, i === 5 ? 1 : undefined), reason);
}
probe(row, 'omitted ray', rows => rows.splice(1, 1), 'missing ray residue');
probe(row, 'duplicate ray', rows => rows.splice(1, 0, rows[1]), 'repeated ray residue');
probe(rays + '/radii.csv', 'radial maximum', field(3), 'radial maximum mismatch');
probe(status, 'step sum', field(4), 'per-mask steps');
probe(status, 'D witness', field(12), 'per-mask D/witness');
probe(status, 'delay distribution', rows => { rows[1] = rows[1].replace(/:\d+/, ':999'); },
  'per-mask delay histogram');
probe('counts/3x5/anchors.csv', 'hit mask', field(2), 'anchor mismatch', 'n3x5');
probe('counts/3x5/by-mask.csv', 'omitted mask', rows => rows.splice(1, 1), 'omitted mask', 'n3x5');
probe(direct, 'near E witness', field(8), 'per-mask E/witness', 'n3x5');
probe(direct, 'near step sum', field(4), 'per-mask steps', 'n3x5');
assert.equal(rejected, 21);
