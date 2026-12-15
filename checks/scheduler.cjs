const fs=require("node:fs"),vm=require("node:vm");
const source=fs.readFileSync(process.argv[2],"utf8").match(/<script>([\s\S]*?)<\/script>/)[1];
const fields={zone:{value:0},season:{value:0},hour:{value:9},settings:{addEventListener(){}},result:{}};
const run=vm.runInNewContext(source+"\nrender",{document:{getElementById:id=>fields[id]}},{timeout:1000});
let results=[];
for (let z=0;z<4;z++)for(let s=0;s<3;s++)for(let h=5;h<=21;h++){
fields.zone.value=z;fields.season.value=s;fields.hour.value=h;
const times=[...run().matchAll(/(\d\d:\d\d) UTC( · (?:previous|next) day)?/g)].map(m=>[m[1],m[2]||""]);
if(times.length!==4)throw Error('invalid result length');
results.push([z,s,h,times])}
console.log(JSON.stringify(results))