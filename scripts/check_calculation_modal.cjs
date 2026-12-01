// Own local HTML component only. Never controls Orca or contacts a printer.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const {pathToFileURL}=require('node:url');
const {chromium}=require(process.env.WAVE_PLAYWRIGHT||'playwright');

(async()=>{
  const folder=path.resolve(process.argv[2]),output=path.resolve(process.argv[3]);fs.mkdirSync(output,{recursive:true});
  const fixture=JSON.parse(fs.readFileSync(path.join(folder,'result.json'),'utf8'));
  const browser=await chromium.launch({headless:true,executablePath:process.env.WAVE_BROWSER});
  const outcomes=[];
  try{
    for(const [file,width,height,theme] of [['model',1580,1000,'dark'],['model',390,844,'light'],['dock',390,844,'dark']]){
      const input=path.join(folder,file+'.html'),html=fs.readFileSync(input,'utf8');
      const state=JSON.parse(html.match(/<script id="initial-state" type="application\/json">([\s\S]*?)<\/script>/)[1]);
      const page=await browser.newPage({viewport:{width,height}}),errors=[];
      page.on('pageerror',e=>errors.push(e.message));
      await page.addInitScript(({state,theme})=>{
        window.commands=[];window.orca={onMessage:fn=>window.hostReceive=fn,postMessage:m=>{
          const data=typeof m==='string'?JSON.parse(m):m;window.commands.push(data);
          if(data.action==='refresh')window.hostReceive?.({type:'state',state});
        }};
        document.addEventListener('DOMContentLoaded',()=>document.documentElement.dataset.theme=theme);
      },{state,theme});
      await page.goto(pathToFileURL(input).href);
      const modal=page.locator('#calculation-modal'),bar=page.getByRole('progressbar',{name:'Progresso estimado do cálculo'});
      const inject=extras=>page.evaluate(({state,extras})=>window.orcaWaveReceive({type:'state',state:{...state,
        build_client_request_id:window.commands.findLast(m=>m.action==='build_surface')?.client_request_id,...extras}}),{state,extras});
      await page.locator('.pick-object').first().click();await page.locator('#guide-next').click();
      await modal.waitFor({state:'visible'});
      assert.equal(await modal.locator('button').count(),1);
      assert.equal(await page.locator('#cancel-build').innerText(),'Cancelar');
      assert.equal(await bar.getAttribute('max'),'100');assert.equal(await bar.evaluate(el=>el.value),0);
      assert.match(await page.locator('#calculation-estimate').innerText(),/Estimando/);
      const calc={job_id:'job-one',active:true,percent:37,elapsed_seconds:90,
        estimated_remaining_seconds:600,phase:'Conferindo as transições…'};
      await inject({sequence:20,status:'processing',message:calc.phase,calculation:calc});
      assert.equal(await bar.evaluate(el=>el.value),37);
      assert.match(await page.locator('#calculation-estimate').innerText(),/10 min/);
      assert.match(await page.locator('#calculation-elapsed').innerText(),/1 min 30 s/);
      assert.equal(await page.locator('#cancel-build').evaluate(el=>el===document.activeElement),true);
      assert.match(await modal.evaluate(el=>getComputedStyle(el,'::backdrop').backgroundColor),/rgba/);
      let blocked=false;
      try{await page.locator('#theme').click({timeout:200})}catch(e){blocked=e.name==='TimeoutError'}
      assert.equal(blocked,true,'background must be inert while modal is open');
      await page.screenshot({path:path.join(output,`${file}-${width}-${theme}-calculating.png`)});
      await inject({sequence:21,status:'processing',calculation:{...calc,elapsed_seconds:900,percent:12,
        estimated_remaining_seconds:null,estimate_exceeded:true}});
      assert.equal(await bar.evaluate(el=>el.value),37,'replanning and elapsed time cannot move the bar backwards or finish it');
      assert.match(await page.locator('#calculation-estimate').innerText(),/Mais tempo/);
      if(file==='dock')await page.keyboard.press('Escape');else await page.locator('#cancel-build').click();
      await page.keyboard.press('Escape');
      await page.evaluate(()=>document.querySelector('#cancel-build').click());
      const cancels=await page.evaluate(()=>window.commands.filter(m=>m.action==='cancel_build'));
      assert.equal(cancels.length,1);assert.equal(cancels[0].job_id,'job-one');
      assert.equal(await page.locator('#cancel-build').isDisabled(),true);
      assert.match(await page.locator('#calculation-phase').innerText(),/Cancelando/);
      await inject({sequence:22,status:'processing',calculation:{...calc,cancel_requested:true}});
      assert.equal(await modal.isVisible(),true,'wait for worker acknowledgement');
      await page.screenshot({path:path.join(output,`${file}-${width}-${theme}-cancelling.png`)});
      await inject({sequence:23,status:'slicing_required',message:'Cálculo cancelado.',calculation:null,result:null});
      await modal.waitFor({state:'hidden'});
      await page.locator('#guide-next').click();await modal.waitFor({state:'visible'});
      assert.equal(await bar.evaluate(el=>el.value),0,'new attempt starts at zero');
      await inject({sequence:24,status:'processing',calculation:{...calc,job_id:'job-two',percent:65}});
      const result=structuredClone(fixture);result.revision=state.revision;result.object_id=String(state.objects[0].id);
      result.settings=await page.evaluate(()=>window.commands.findLast(m=>m.action==='build_surface').settings);
      result.report.warp={transition_kernel:'cubic_spline_phase_v1',reference_certificate_version:2};
      await inject({sequence:25,status:'ready',result,calculation:{...calc,active:false,completed:true,percent:100}});
      assert.equal(await bar.evaluate(el=>el.value),100);
      await page.screenshot({path:path.join(output,`${file}-${width}-${theme}-complete.png`)});
      await modal.waitFor({state:'hidden'});
      assert.equal(await page.locator('body').getAttribute('data-guide-step'),'4');
      // A failed new task closes the modal without ever presenting 100%.
      await inject({sequence:30,status:'slicing_required',revision:'changed-project',result:null,calculation:null});
      await page.locator('#guide-next').click();await page.locator('#guide-next').click();await modal.waitFor({state:'visible'});
      await inject({sequence:31,status:'error',revision:'changed-project',message:'Fixture failure',result:null,calculation:null});
      await modal.waitFor({state:'hidden'});
      assert.equal(await page.locator('#calculation-progress').evaluate(el=>el.value),0);
      assert.equal(await page.evaluate(()=>window.commands.some(m=>/print|upload|send_file|open_preview/.test(m.action))),false);
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
      assert.deepEqual(errors,[]);
      outcomes.push({file,width,height,theme,pending_zero:true,one_cancel_button:true,background_inert:true,
        real_stage_progress:true,overrun_explained:true,cancel_once:true,cancel_waits_for_worker:true,
        success_only_100:true,error_never_100:true,errors});await page.close();
    }
  }finally{await browser.close()}
  const report={status:'PASS_CALCULATION_MODAL_COMPONENT',native_orca_controlled:false,printer_contacted:false,outcomes};
  fs.writeFileSync(path.join(output,'validation.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report));
})().catch(e=>{console.error(e);process.exitCode=1});
