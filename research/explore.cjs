const E=require('./engine.cjs');
const assert=require('node:assert/strict');
const H=+(process.argv[2]||256);
const {list,ref,low,high}=E.blankTrace(H,3);
let failed=0,far=0,count=0,maxE=0,maxF=0,stats={},rows=[],max0,max1;
console.log({ref,low,high,length:list.length});
function show(seed){return seed.map(z=>[E.X(z),E.Y(z)])}
for(let i=0;i<6;i++){
 const cases=E.cases(E.tri[i],H,list);
 let near=0,k=0;
 for(let a of cases) {
   if(!a.far && !process.argv[3])continue;
   const r=E.run(a.seed);
   assert.equal(r.contact,a.t);
   if(r.onset>maxE){maxE=r.onset;max0={seed:show(a.seed),r}}
   if(r.defects>maxF){maxF=r.defects;max1={seed:show(a.seed),r}}
   count++;
   if(!a.far){near++;continue}
   far++;k++;
   let c=E.cuts(r,Math.min(...a.seed.map(E.h)));
   if(!c.length){
     failed++;
     console.log('No cut',i,k,show(a.seed),r,'plain',E.cuts(r,Math.min(...a.seed.map(E.h)),0).length)
     continue;
   }
   const key=c[0].delay+'/'+c[0].def+'/'+c[0].cross;
   stats[key]=(stats[key]||0)+1;
   if(c[0].delay!==104)rows.push({i,k,seed:show(a.seed),r,cut:c[0]});
 }
 console.log(i,cases.length,near,k);
}
console.log(JSON.stringify({count,far,failed,stats,max0,max1,rows},null,1));
