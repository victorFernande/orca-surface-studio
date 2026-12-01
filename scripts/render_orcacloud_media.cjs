// Render repository-owned artwork and labelled component captures. No native UI or printer I/O.
const fs=require('node:fs'),path=require('node:path');
const {chromium}=require(process.env.WAVE_PLAYWRIGHT||'playwright');
const root=path.resolve(__dirname,'..'),input=path.resolve(process.argv[2]);
const assets=path.join(root,'assets/orcacloud');fs.mkdirSync(assets,{recursive:true});
const escape=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const data=(file,mime='image/png')=>`data:${mime};base64,${fs.readFileSync(file).toString('base64')}`;
const iconFile=path.join(root,'src/orca_wave_studio/assets/icon.svg'),icon=data(iconFile,'image/svg+xml');
const app=data(path.join(input,'guided/1580-false-1-model.png'));
const modal=data(path.join(input,'modal/model-1580-dark-calculating.png'));

function poster(title,lead,points,picture,caption){
 return `<!doctype html><html><head><meta charset="utf-8"><style>
 *{box-sizing:border-box}body{margin:0;width:1600px;height:900px;overflow:hidden;background:#111820;color:#f0f5f8;font-family:"Segoe UI",Arial,sans-serif}
 header{height:126px;padding:34px 55px;display:flex;align-items:center;gap:18px;border-bottom:1px solid #2b3c46}header img{width:62px;height:62px}header b{font-size:30px;letter-spacing:-.7px}header span{margin-left:auto;border:1px solid #9c732c;background:#2c2518;color:#ffd590;border-radius:7px;font-size:15px;padding:9px 16px}
 main{display:grid;grid-template-columns:465px 1fr;gap:42px;padding:43px 55px 18px;height:646px;align-items:center}h1{font-size:51px;line-height:1.08;letter-spacing:-1.8px;margin:0 0 24px;white-space:pre-line}h1 em{color:#00d2b3;font-style:normal}p{font-size:22px;line-height:1.55;color:#b4c6cf;margin:0 0 26px}ul{list-style:none;margin:0;padding:0;display:grid;gap:13px}li{font-size:19px;line-height:1.45;padding-left:18px;border-left:3px solid #00b79e;color:#d3dfe6}
 .picture{min-width:0}.picture>img{width:100%;max-height:548px;object-fit:contain;border:1px solid #364752;border-radius:12px;display:block;background:#1a222b;box-shadow:0 16px 50px #0005}.caption{font-size:14px;color:#9cafba;margin:13px 0 0;line-height:1.5}
 .facts{border:1px solid #30434c;background:#17212a;border-radius:12px;padding:32px;display:grid;gap:23px}.facts div{font-size:24px;border-bottom:1px solid #2b3b46;padding-bottom:20px;line-height:1.4}.facts small{display:block;font-size:15px;color:#9bb0bb;margin-top:8px}.facts strong{color:#00d2b3}
 footer{margin:0 55px;height:108px;border-top:1px solid #35444e;padding-top:17px}.warning{font-size:19px;font-weight:650;color:#ffd080;line-height:1.5}.credit{display:flex;justify-content:space-between;font-size:14px;color:#8da4b1;margin-top:12px}
 </style></head><body><header><img src="${icon}"><b>Orca Surface Studio</b><span>DRAFT · EXPERIMENTAL · 0.16.6</span></header><main><section><h1>${title}</h1><p>${lead}</p><ul>${points.map(p=>'<li>'+escape(p)+'</li>').join('')}</ul></section><section class="picture">${picture?'<img src="'+picture+'">':`<div class="facts"><div><strong>Windows first</strong><small>Compatible OrcaSlicer 2.5.1 build with Python plugin support.</small></div><div><strong>OctoPrint upload only</strong><small>Normal upload does not select the file or start printing.</small></div><div><strong>Klipper adapters pending</strong><small>No universal printer or manager compatibility claim.</small></div><div><strong>Check head clearance</strong><small>A curve-height limit does not certify collision-free motion.</small></div></div>`}<p class="caption">${escape(caption)}</p></section></main><footer><div class="warning">USE AT YOUR OWN RISK. Supervise the entire print.<br>Layer counts and layer numbers may be inaccurate for non-planar toolpaths.</div><div class="credit"><span>Prepared for review — not published on Orca Cloud</span><span>By @VictorFernande · Independent project</span></div></footer></body></html>`;
}

(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.WAVE_BROWSER}),media=[],errors=[];
 try{
  const page=await browser.newPage({viewport:{width:512,height:512}});
  page.on('pageerror',e=>errors.push(e.message));await page.route(/^https?:/,route=>route.abort());
  await page.setContent(`<style>html,body{margin:0;width:512px;height:512px;background:transparent}img{width:512px;height:512px;display:block}</style><img src="${icon}">`);
  await page.locator('img').evaluate(el=>el.decode());
  await page.screenshot({path:path.join(assets,'icon.png'),omitBackground:true});
  await page.addStyleTag({content:'html,body{background:#151b20}'});
  await page.screenshot({path:path.join(assets,'icon.jpg'),type:'jpeg',quality:95});
  fs.copyFileSync(iconFile,path.join(assets,'icon.svg'));
  for(const file of ['icon.png','icon.jpg','icon.svg'])media.push({file,kind:'icon',width:file.endsWith('.svg')?64:512,height:file.endsWith('.svg')?64:512,provenance:'Existing repository-owned 30-degree vector identity; rasterized locally.'});
  await page.setViewportSize({width:1600,height:900});
  const posters=[
   ['thumbnail.png',poster('Follow the surface.\n<em>Study the movement.</em>','A guided workspace for experimental non-planar toolpath studies.',
    ['Select a model and eligible areas','Calculate with the selected Orca profile','Inspect movement in Preview'],app,'Local UI component illustration. Generic fixture profile; not a native integration or physical print test.')],
   ['banner-progress.png',poster('Understand\n<em>each calculation.</em>','Estimated time, stage-based progress and a single Cancel button.',
    ['Background stays dimmed while calculating','100% only after a successful calculation','Cancel calculation — not the printer job'],modal,'Local component demonstration. Time and percentage values are illustrative.')],
   ['banner-compatibility.png',poster('Current scope.\n<em>Compatibility notes.</em>','The current candidate is experimental. Review the limits before using it.',
    ['Layer counts may be inaccurate','Not every model or surface is supported','Native and physical validation are pending'],null,'Compatibility statements describe the current candidate, not a claim of production readiness.')]
  ];
  for(const [file,html] of posters){
   await page.setContent(html);await page.locator('img').evaluateAll(imgs=>Promise.all(imgs.map(i=>i.decode())));
   const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>1600||document.documentElement.scrollHeight>900);
   if(overflow)throw new Error('Artwork overflows its frame: '+file);
   await page.screenshot({path:path.join(assets,file)});
   media.push({file,kind:file==='thumbnail.png'?'cover':'banner',width:1600,height:900,provenance:'Repository-owned HTML/CSS composition using existing identity and explicitly labelled component captures.'});
  }
  const reference='preview-benchy-reference.jpg';
  fs.copyFileSync(path.join(root,'docs/images/spacing-v0162/03-preview-casco.jpg'),path.join(assets,reference));
  const dimensions=await page.evaluate(async url=>{const img=new Image();img.src=url;await img.decode();return [img.naturalWidth,img.naturalHeight]},data(path.join(assets,reference),'image/jpeg'));
  media.push({file:reference,kind:'native-preview-reference',width:dimensions[0],height:dimensions[1],provenance:'Byte-identical copy of docs/images/spacing-v0162/03-preview-casco.jpg; Orca native Preview from 0.16.2. Not a native or physical validation of candidate 0.16.6.'});
  if(errors.length)throw new Error(errors.join(';'));
  fs.writeFileSync(path.join(assets,'media.json'),JSON.stringify({schema_version:1,status:'draft',media},null,2)+'\n');
  const cards=media.filter(m=>m.kind!=='icon').map(m=>`<article><h2>${escape(m.file)}</h2><img src="../../assets/orcacloud/${escape(m.file)}"><p>${escape(m.provenance)}</p></article>`).join('');
  fs.writeFileSync(path.join(root,'docs/orcacloud/PREVIEW.html'),`<!doctype html><html lang="pt"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Surface Studio — pré-publicação</title><style>body{margin:30px auto;padding:0 24px;max-width:1250px;background:#111820;color:#e7eff4;font:16px/1.6 "Segoe UI",sans-serif}a{color:#00d2b3}.notice{padding:18px;border-left:5px solid #ffbc51;background:#322410}article{margin:35px 0}img{width:100%;height:auto;border:1px solid #35434c;border-radius:10px}p{color:#b4c5cf}</style><h1>Orca Surface Studio — rascunho 0.16.6</h1><div class="notice">Preparado para revisão. Não publicado no Orca Cloud. A contagem de layers pode ficar incorreta. As capturas de componente não comprovam integração nativa nem impressão física.</div><p><a href="LISTING_PT.md">Português</a> · <a href="LISTING_EN.md">English</a> · <a href="ORCACLOUD_BILINGUAL.md">Descrição bilíngue</a> · <a href="CHECKLIST.md">Pendências</a></p>${cards}</html>`);
  console.log(JSON.stringify({status:'DRAFT_MEDIA_RENDERED',images:media.length,errors,printer_contacted:false}));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
