// Draws the formulas of the handbooks: fills "html" from "tex" in content/*/handbook/*.json.
// Run after changing a formula:  npm i katex  then  node src/formulas.js
const fs=require('fs'),path=require('path'),katex=require('katex');let n=0;const C=path.join(__dirname,'../content');
for(const a of fs.readdirSync(C)){const d=path.join(C,a,'handbook');if(!fs.existsSync(d))continue;
  for(const f of fs.readdirSync(d).filter(f=>f.endsWith('.json'))){const p=path.join(d,f),h=JSON.parse(fs.readFileSync(p,'utf8'));
    for(const x of h.formulas){x.html=katex.renderToString('\\displaystyle '+x.tex,{throwOnError:true,strict:false});n++}
    fs.writeFileSync(p,JSON.stringify(h,null,1))}}
console.log(n+' formulas drawn');
