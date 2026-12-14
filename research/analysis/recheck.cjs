// Sanity checks on different depths, without invoking the strip test.
// These checks validate concrete points only. The proof is in strips.cjs.
'use strict';
const {run,hr,onset,channels,polyominoes,standard}=require('./strips.cjs');
const fs=require('node:fs'), path=require('node:path');
const assert=require('node:assert/strict');
const lines=fs.readFileSync(path.resolve(__dirname,'triomino.csv'),'utf8').trim().split(/\r?\n/);
const fields=lines.shift().split(',');
const rows=new Map();
for (const line of lines) {
  const [,name,rest]=/^"([^"]+)",(.*)$/.exec(line);
  const values=rest.split(',');
  assert.equal(values.length+1,fields.length);
  const record=Object.fromEntries(values.map((v,i)=>[fields[i+1],['left','right'].includes(v)?v:+v]));
  const k=[name,record.h,record.r].join(';');
  assert(!rows.has(k));
  rows.set(k,record);
}
assert.equal(rows.size,152);
const word=standard.join('');
assert.equal((word+word).indexOf(word,1),104);
let tests=0,largest=-Infinity,smallest=Infinity,exceptional=0;
for (const [name,points] of polyominoes(3)) {
  const shape=points.map(hr);
  for (const ch of channels(shape)) {
    const key=[name,ch.h,ch.r].join(';');
    const row=rows.get(key);
    assert(rows.delete(key));
    assert(row.first>=ch.hitFrom);
    assert.equal(row.hitBase,ch.hitBase);
    assert.equal(row.hitFrom,ch.hitFrom);
    assert.equal(row.onsetBase-row.hitBase,row.delayBase);
    if(row.slope===104){
      smallest=Math.min(smallest,row.delayBase);
      largest=Math.max(largest,row.delayBase);
    } else {
      assert.equal(row.slope,208);
      exceptional++;
    }
    for(const n of [row.first,row.first+1,41,101,151]){
      const seed=shape.map(([i,j])=>[ch.h+n*4+i,ch.r+j]);
      const {begin,hit}=run(seed);
      assert.equal(hit,ch.hitBase+104*n);
      assert.equal(onset(begin),row.onsetBase+n*row.slope);
      tests++;
    }
  }
}
assert.equal(rows.size,0);
assert.deepEqual({tests,exceptional,smallest,largest},{tests:760,exceptional:4,smallest:0,largest:54659});
console.log({tests,exceptional,smallest,largest});
