// Renders brand overlays (1080x1920 PNG, transparent top, ivory text panel below) for premium shorts,
// and 1080x1350 carousel slides. Usage: node render.js <spec.json> <outdir>
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const [spec,out]=process.argv.slice(2);const S=JSON.parse(fs.readFileSync(spec,'utf8'));fs.mkdirSync(out,{recursive:true});
const A=path.join(__dirname,'..','assets');const font=fs.readFileSync(path.join(A,'Marcellus-Regular.ttf')).toString('base64');
const wm=fs.readFileSync(path.join(__dirname,'..','..','public','wordmark.svg'),'utf8').replace(/<g class="glints">[\s\S]*?<\/g><\/svg>/,'</svg>');
const wmb64='data:image/svg+xml;base64,'+Buffer.from(wm).toString('base64');
const css=`<style>@font-face{font-family:M;src:url(data:font/ttf;base64,${font})}*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;background:transparent;font-family:M}
.panel{position:absolute;left:0;right:0;top:1150px;bottom:0;background:#FFFFFF;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 90px}
.rule{width:90px;height:2px;background:#B89A62;margin:0 0 34px}.k{font-size:26px;letter-spacing:.32em;color:#86693A;margin-bottom:22px}
.big{font-size:150px;line-height:1;color:#0B0A0A}.t{font-size:62px;line-height:1.12;color:#0B0A0A}.s{font-family:Helvetica,Arial,sans-serif;font-weight:300;font-size:34px;color:#67625C;margin-top:24px;line-height:1.35}
.wm{position:absolute;left:50%;transform:translateX(-50%);bottom:56px;height:40px}.note{position:absolute;top:1094px;right:28px;font-family:Helvetica,Arial,sans-serif;font-size:20px;color:#fff;opacity:.85;text-shadow:0 1px 3px rgba(0,0,0,.6)}
.end{position:absolute;inset:0;background:#FFFFFF;display:flex;flex-direction:column;align-items:center;justify-content:center}.end img{height:78px}.end .t{margin-top:60px;font-size:54px}.end .s{margin-top:26px}
.car{width:1080px;height:1350px;position:relative;background:#fff;overflow:hidden}.car .ph{position:absolute;left:0;right:0;top:0;height:860px;background:#0B0A0A center/cover}.car .pn{position:absolute;left:0;right:0;top:860px;bottom:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 90px}
</style>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const [i,sc] of (S.scenes||[]).entries()){let h;
 if(sc.end)h=`<div class="end"><img src="${wmb64}"><div class="rule" style="margin:50px 0 0"></div><div class="t">${sc.t}</div><div class="s">${sc.s||''}</div></div>`;
 else h=`<div class="panel"><div class="rule"></div>${sc.k?`<div class="k">${sc.k}</div>`:''}${sc.big?`<div class="big">${sc.big}</div>`:''}${sc.t?`<div class="t"${sc.big?' style="font-size:52px;margin-top:22px"':''}>${sc.t}</div>`:''}${sc.s?`<div class="s">${sc.s}</div>`:''}<img class="wm" src="${wmb64}"></div>${sc.note?`<div class="note">${sc.note}</div>`:''}`;
 await p.setContent(css+h);await p.waitForTimeout(150);await p.screenshot({path:path.join(out,`o${i}.png`),omitBackground:true})}
if(S.carousel){await p.setViewportSize({width:1080,height:1350});for(const [i,c] of S.carousel.entries()){
 const img=c.photo?'data:image/webp;base64,'+fs.readFileSync(path.join(__dirname,'..','..','public','images',c.photo)).toString('base64'):'';
 const h=c.cover?`<div class="car" style="display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 100px"><img src="${wmb64}" style="height:84px"><div class="rule" style="margin:56px 0 46px"></div><div class="t" style="font-size:60px">${c.t}</div><div class="s">${c.s||''}</div></div>`
 :`<div class="car"><div class="ph" style="background-image:url(${img})"></div><div class="pn"><div class="rule"></div>${c.k?`<div class="k">${c.k}</div>`:''}<div class="t" style="font-size:56px">${c.t}</div>${c.s?`<div class="s">${c.s}</div>`:''}</div></div>`;
 await p.setContent(css+'<style>body{width:1080px;height:1350px}</style>'+h);await p.waitForTimeout(150);await p.screenshot({path:path.join(out,`car${i+1}.jpg`),type:'jpeg',quality:90})}}
await b.close()})();
