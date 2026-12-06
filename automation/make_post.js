// Usage: node make_post.js <outdir> <slot:price|card> <hook> <body> <photo|-> [big] [sub]
// Renders a 1080x1920 frame set for a short: photo title frame (if photo), big card, end card.
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const [out,slot,hook,body,photo,big,sub]=process.argv.slice(2);const A=__dirname+'/assets/';
(async()=>{fs.mkdirSync(out,{recursive:true});const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
const font=fs.readFileSync(A+'Marcellus-Regular.ttf').toString('base64');
const wm=fs.readFileSync(A+'goldsouk-wordmark-black.svg','utf8').replace('<svg','<svg style="width:560px;height:auto;display:block"');
const img=f=>'data:image/jpeg;base64,'+fs.readFileSync(A+f).toString('base64');
const css=`<style>@font-face{font-family:M;src:url(data:font/ttf;base64,${font})}body{margin:0}.c{width:1080px;height:1920px;position:relative;overflow:hidden;background:#fff;color:#0B0A0A;font-family:M}.ph{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.sh{position:absolute;inset:0;background:linear-gradient(0deg,rgba(11,10,10,.78) 0%,rgba(11,10,10,0) 58%)}.tt{position:absolute;left:80px;right:80px;bottom:300px;color:#fff;font-size:80px;line-height:1.1}.ctr{display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 90px;box-sizing:border-box}.big{font-size:${big&&big.length>6?150:220}px;line-height:1}.k{font-size:60px;margin-top:30px}.d{font-size:44px;color:#3b3732;line-height:1.35}.r{width:90px;height:1px;background:#B89A62;margin:56px 0}.s{font-size:28px;color:#86693A;letter-spacing:.3em;margin-top:50px}</style>`;
const F=[];
if(photo&&photo!=='-')F.push(`<div class="c"><img class="ph" src="${img(photo)}"><div class="sh"></div><div class="tt">${hook}</div></div>`);
else F.push(`<div class="c ctr"><div class="k" style="font-size:84px;line-height:1.1">${hook}</div></div>`);
if(big)F.push(`<div class="c ctr"><div class="big">${big}</div><div class="k">${sub||''}</div></div>`);
F.push(`<div class="c ctr"><div class="d">${body}</div></div>`);
F.push(`<div class="c ctr">${wm}<div class="r"></div><div class="d" style="color:#0B0A0A">The world's gold souks,<br>priced and explained.</div><div class="s">GOLDSOUK.COM</div></div>`);
for(let i=0;i<F.length;i++){await p.setContent(css+F[i]);await p.waitForTimeout(120);await p.screenshot({path:path.join(out,`f-${i}.png`)})}
console.log(F.length);await b.close()})();
