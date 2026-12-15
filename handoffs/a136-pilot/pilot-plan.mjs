export function planPilot(){
 const app="c923e8ee41671af56ebce31fcc3de66665365351",first=2001,count=300,regressions=[230,582,967,1667,1830];
 const shard=(first,count,width)=>({first,count,width,expected_cases:count+regressions.filter(x=>x<first||x>=first+count).length});
 return {schema:"albumist-a136-pilot-plan-v1",mode:"PLAN_ONLY",app_commit:app,source_pins:{
 "Sources/AlbumistTestSupport/Fixtures.swift":"920f7ee239e1a90404411409f08f933f2ddf47c4",
 "Tests/AlbumistEngineTests/RandomLibraryTests.swift":"7b09db51a3e38a856431bc15dea4af33b54b3dfc",
 "Tests/AlbumistEngineTests/LoadTests.swift":"2de6fb2b0e3760a9a0a277739cfb0b0fcd0324af",
 "Tests/AlbumistEngineTests/UndoCampaignTests.swift":"69fd16160343c38cb7ccbac01e2bd48e4290ace2"},
 patch:{source:"3042f24",path:"handoffs/a133-oracle/k2-erster-seed.patch",sha256:"d8a1852763a78533406a26c8b5971f1892ba02b864c43f18130cf443a4b93f2e",apply_check_required:true,post_patch_pin_required:true},
 regressions,calibration:[1,2,4,6,8].map(width=>({id:"width-"+width,conditional:width===8,shards:[shard(first,count,width)]})),
 mixed:[{id:"single-6",shards:[shard(first,count,6)]},{id:"split-4-2",shards:[shard(first,200,4),shard(first+200,100,2)]}],
 reserves:{cpu_capacity:1,available_ram_gib:8,free_disk_gib:15},
 notes:["all calibration repeats are intentional, not new coverage","width 8 only after reserve and responsive control proven","K6 mix after exact campaign pin/acceptance","no dispatch or shell execution"]};
}

export function evaluatePilot(rows){
 const plan=planPilot(),finite=x=>typeof x==="number"&&Number.isFinite(x);
 const valid=x=>x&&[1,2,4,6,8].includes(x.width)&&x.app_commit===plan.app_commit&&/^[a-f0-9]{64}$/.test(x.panel_sha256??"")&&x.unique_seeds===300&&x.observed_cases===305&&x.failed===0&&x.group_empty===true&&x.reference_match===true&&x.control_responsive===true&&x.cpu_reserve_proven===true&&finite(x.seconds)&&x.seconds>0&&finite(x.min_available_ram_gib)&&x.min_available_ram_gib>=8&&finite(x.min_free_disk_gib)&&x.min_free_disk_gib>=15;
 if(!Array.isArray(rows)||!rows.every(valid)||new Set(rows.map(x=>x.width)).size!==rows.length||new Set(rows.map(x=>x.panel_sha256)).size!==1||![1,2,4,6].every(w=>rows.some(x=>x.width===w)))return {status:"INCOMPLETE_OR_INVALID",width:null};
 const best=rows.slice().sort((a,b)=>a.seconds-b.seconds||a.width-b.width)[0];
 return {status:"CANDIDATE_ONLY",width:best.width,unique_seeds_per_second:300/best.seconds,requires_mixed_load_confirmation:true};
}
