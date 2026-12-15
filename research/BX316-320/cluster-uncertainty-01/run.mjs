export function experiment(){
  const cfg={seed:20261215,repeats:2000,groups:[20,40,80],rows_per_group:20,marginal_discordance:0.30,true_paired_gain:0,critical:{20:2.093,40:2.023,80:1.990},conditions:["iid","clustered"]};
  function rng(seed){let s=seed>>>0;return ()=>{s=(Math.imul(1664525,s)+1013904223)>>>0;return s/4294967296}}
  const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
  const variance=a=>{const m=mean(a);return a.reduce((s,x)=>s+(x-m)**2,0)/(a.length-1)};
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const out=[];let checks=0;
  for(const [ci,condition] of cfg.conditions.entries())for(const G of cfg.groups){
    const R=rng(cfg.seed+1000*ci+G);
    let coversI=0,coversG=0,wi=0,wg=0,observed=0;
    const records=[];
    for(let rep=0;rep<cfg.repeats;rep++){
      const rows=[],group=[];
      for(let g=0;g<G;g++){
        const sign=R()<.5?-1:1;
        const p=condition==="clustered"?.15+.10*sign:.15;
        const n=condition==="clustered"?.15-.10*sign:.15;
        let sum=0;
        for(let j=0;j<cfg.rows_per_group;j++){const u=R(),d=u<p?1:u<p+n?-1:0;rows.push(d);sum+=d}
        group.push(sum/cfg.rows_per_group);
      }
      const m=mean(rows),mg=mean(group);
      check(Math.abs(m-mg)<1e-12,"equal-sized group mean mismatch");checks++;
      const halfI=1.96*Math.sqrt(variance(rows)/rows.length),halfG=cfg.critical[G]*Math.sqrt(variance(group)/G);
      // Independent integer sufficient-statistics implementation of both variance calculations.
      const sum=rows.reduce((s,x)=>s+x,0),ss=rows.reduce((s,x)=>s+x*x,0);
      const gs=group.map(x=>Math.round(x*cfg.rows_per_group)),gss=gs.reduce((s,x)=>s+x*x,0);
      const i2=1.96*Math.sqrt((ss-sum*sum/rows.length)/(rows.length-1)/rows.length);
      const g2=cfg.critical[G]*Math.sqrt((gss-sum*sum/G)/(G-1)/G)/cfg.rows_per_group;
      check(Math.abs(halfI-i2)<1e-12&&Math.abs(halfG-g2)<1e-12,"SE replay");checks++;
      const hitI=Math.abs(m)<=halfI,hitG=Math.abs(m)<=halfG;
      coversI+=Number(hitI);coversG+=Number(hitG);wi+=2*halfI;wg+=2*halfG;observed+=m;
      records.push([sum,ss,gss,Number(hitI),Number(hitG)]);
    }
    const rate=k=>k/cfg.repeats;
    out.push({condition,groups:G,rows:G*cfg.rows_per_group,repeats:cfg.repeats,mean_gain:observed/cfg.repeats,iid_coverage:rate(coversI),group_coverage:rate(coversG),iid_mean_width:wi/cfg.repeats,group_mean_width:wg/cfg.repeats,monte_carlo_se_iid:Math.sqrt(rate(coversI)*(1-rate(coversI))/cfg.repeats),monte_carlo_se_group:Math.sqrt(rate(coversG)*(1-rate(coversG))/cfg.repeats),records});
  }
  check(out.every(x=>x.records.length===cfg.repeats),"record count");checks++;
  return {cfg,checks,total_replicates:cfg.repeats*cfg.groups.length*cfg.conditions.length,synthetic:true,out};
}

if (typeof process !== 'undefined' && process.argv[1]?.endsWith('/run.mjs')) console.log(JSON.stringify(experiment()));
