const cases=[["正常转派",24,24,[["a1","A","林",0,0],["a2","A","陈",10,10]],"陈"],["预登记的转派尚未生效",24,24,[["a1","A","林",0,0],["a2","A","陈",30,15]],"林"],["补录不能改写当天建议",24,24,[["a1","A","林",0,0],["a2","A","陈",10,28]],"林"],["用后来证据重算同一时点",24,29,[["a1","A","林",0,0],["a2","A","陈",10,28]],"陈"],["更新较晚的是另一机会",24,24,[["a1","A","林",0,0],["b1","B","周",21,21]],"林"],["同机会同生效点冲突",24,24,[["a1","A","林",0,0],["a2","A","陈",10,15],["a3","A","周",10,19]],"REVIEW"],["同证据重复投递",24,24,[["a1","A","林",0,0],["a2","A","陈",10,15],["a2","A","陈",10,15]],"陈"],["没有当前机会证据",24,24,[["b1","B","周",0,0]],"UNKNOWN"],["旧转派补录不能压过新转派",24,24,[["a1","A","林",0,0],["a2","A","周",5,22],["a3","A","陈",17,17]],"陈"],["明确解除后不能回退到上位负责人",24,24,[["a1","A","林",0,0],["a2","A",null,15,16]],"UNASSIGNED"],["同证据ID载荷冲突",24,24,[["a1","A","林",0,0],["a2","A","周",10,15],["a2","A","陈",15,18]],"REVIEW"]];
function choose(mode,decision,cutoff,rows){
 let visible=rows.filter(r=>r[4]<=cutoff && (mode==='latest'||r[1]==='A'));
 if(mode==='latest'){return visible.slice().sort((a,b)=>b[4]-a[4])[0]?.[2]??'UNKNOWN'}
 if(mode==='two') visible=visible.filter(r=>r[3]<=decision);
 const byId=new Map();
 for(const [id,,owner,effective] of visible){
  const sig=JSON.stringify([owner,effective]);
  if(byId.has(id)&&byId.get(id)!==sig)return 'REVIEW';
  byId.set(id,sig);
 }
 if(!visible.length)return 'UNKNOWN';
 const field=mode==='two'?3:4;
 const most=Math.max(...visible.map(r=>r[field]));
 const owners=new Set(visible.filter(r=>r[field]===most).map(r=>r[2]));
 return owners.size>1?'REVIEW':([...owners][0]??'UNASSIGNED');
}
function permutations(rows){
 if(rows.length<2)return [rows];
 return rows.flatMap((row,i)=>permutations(rows.filter((_,j)=>i!==j)).map(p=>[row,...p]));
}
const results={};for(const mode of ['latest','scoped','two']){
 let original=0, permutationHits=0, total=0;
 for(const [label,h,k,rows,expect] of cases){
  original+=Number(choose(mode,h,k,rows)===expect);
  const rotations=permutations(rows);
  for(const rotation of rotations){permutationHits+=Number(choose(mode,h,k,rotation)===expect);total++;}
 }
 results[mode]={original,permutationHits,total};
}
const distinct=cases.reduce((n,c)=>n+new Set(permutations(c[3]).map(x=>JSON.stringify(x))).size,0);
if(results.two.original!==cases.length || results.two.permutationHits!==results.two.total) throw new Error('Two-clock regression');
console.log(JSON.stringify({cases:cases.length,distinctSequencesAcrossCases:distinct,results},null,2));
