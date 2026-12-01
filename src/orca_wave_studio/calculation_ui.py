"""Modal calculation status; all printer and worker actions stay in the host."""
STYLE=r'''
.calculation-modal{width:min(520px,calc(100% - 28px));max-height:calc(100% - 28px);overflow:auto;margin:auto;padding:28px;border:1px solid var(--border-strong);border-radius:14px;background:var(--bg-panel);color:var(--text-main);font:inherit;box-shadow:0 24px 90px #0008}
.calculation-modal::backdrop{background:rgba(5,9,14,.76);backdrop-filter:blur(2px)}
.calculation-modal h2{font-size:23px;letter-spacing:-.5px;margin:8px 0 18px}.calculation-modal .calc-stage{min-height:42px;color:var(--text-muted);overflow-wrap:anywhere;line-height:1.6}.calc-progress-row{display:flex;justify-content:space-between;align-items:baseline;margin:20px 0 9px}.calc-progress-row strong{font:600 38px/1 var(--font-mono);color:var(--orca-accent-hover)}.calc-progress-row span{font-size:12px;color:var(--text-muted)}
.calculation-modal progress{display:block;appearance:none;width:100%;height:10px;border:0;border-radius:6px;overflow:hidden;background:var(--bg-input);accent-color:var(--orca-accent-hover)}.calculation-modal progress::-webkit-progress-bar{background:var(--bg-input)}.calculation-modal progress::-webkit-progress-value{background:var(--orca-accent-hover);border-radius:6px}.calculation-modal progress::-moz-progress-bar{background:var(--orca-accent-hover);border-radius:6px}
.calc-times{display:grid;grid-template-columns:1fr 1fr;gap:18px;padding:20px 0 16px}.calc-times small{display:block;margin-bottom:5px}.calc-times p{color:var(--text-main);font-size:15px;font-variant-numeric:tabular-nums}.calc-estimate-note{font-size:12px;line-height:1.65;margin-bottom:22px}.calculation-modal #cancel-build{min-height:42px;width:100%}
@media(max-width:480px){.calculation-modal{padding:22px}.calculation-modal h2{font-size:21px}.calc-times{gap:12px}.calc-times p{font-size:13px}}
'''

SCRIPT=r'''
function createCalculationModal(send,cancelButton){
  const make=(tag,cls,text)=>{const el=document.createElement(tag);if(cls)el.className=cls;if(text)el.textContent=text;return el};
  const dialog=make('dialog','calculation-modal');dialog.id='calculation-modal';dialog.setAttribute('aria-modal','true');
  dialog.setAttribute('aria-labelledby','calculation-title');dialog.setAttribute('aria-describedby','calculation-estimate-note');
  const eyebrow=make('div','smallcap','SURFACE STUDIO · CÁLCULO'),title=make('h2','','Calculando movimento');title.id='calculation-title';
  const phase=make('p','calc-stage','Preparando o cálculo…');phase.id='calculation-phase';phase.setAttribute('role','status');
  const row=make('div','calc-progress-row'),percent=make('strong','','0%');percent.id='calculation-percent';
  row.append(make('span','','Progresso estimado'),percent);
  const bar=make('progress');bar.id='calculation-progress';bar.max=100;bar.value=0;bar.setAttribute('aria-label','Progresso estimado do cálculo');
  const times=make('div','calc-times'),estimate=make('div'),elapsed=make('div');
  const estimateText=make('p','','Estimando…'),elapsedText=make('p','','0 s');estimateText.id='calculation-estimate';elapsedText.id='calculation-elapsed';
  estimate.append(make('small','','Tempo restante estimado'),estimateText);elapsed.append(make('small','','Tempo decorrido'),elapsedText);times.append(estimate,elapsed);
  const note=make('p','calc-estimate-note','Estimativa aproximada por etapas e pelo histórico local. Pode mudar conforme a peça. Nenhum arquivo é enviado à impressora durante o cálculo.');note.id='calculation-estimate-note';
  dialog.append(eyebrow,title,phase,row,bar,times,note,cancelButton);document.body.append(dialog);
  let wasActive=false,cancelRequested=false,lastPercent=0,lastJob=null,finishTimer=0,restoreFocus=null,jobId=null;
  const duration=seconds=>seconds<60?Math.ceil(seconds)+' s':Math.floor(seconds/60)+' min'+(seconds%60?' '+Math.floor(seconds%60)+' s':'');
  const estimateDuration=seconds=>seconds<60?'cerca de '+Math.max(5,Math.ceil(seconds/5)*5)+' s':'cerca de '+Math.ceil(seconds/60)+' min';
  function close(){clearTimeout(finishTimer);if(dialog.open)dialog.close();if(restoreFocus?.isConnected&&!restoreFocus.disabled)restoreFocus.focus();restoreFocus=null}
  function cancel(){
    if(!wasActive||cancelRequested)return;
    cancelRequested=true;cancelButton.disabled=true;phase.textContent='Cancelando o cálculo…';estimateText.textContent='Aguardando encerramento';
    send('cancel_build',jobId?{job_id:jobId}:{});
  }
  cancelButton.onclick=cancel;dialog.addEventListener('cancel',event=>{event.preventDefault();cancel()});
  return {update({active,calculation,completed,pending,phase:message}){
    if(active){
      clearTimeout(finishTimer);
      if(!wasActive){lastPercent=0;cancelRequested=false;lastJob=null;restoreFocus=document.activeElement}
      if(calculation?.job_id&&lastJob&&calculation.job_id!==lastJob){lastPercent=0;cancelRequested=false}
      jobId=calculation?.job_id||null;if(jobId)lastJob=jobId;
      wasActive=true;title.textContent='Calculando movimento';
      cancelRequested=cancelRequested||Boolean(calculation?.cancel_requested);
      const value=Number.isFinite(calculation?.percent)?Math.max(0,Math.min(99,Math.floor(calculation.percent))):0;
      lastPercent=Math.max(lastPercent,value);bar.value=lastPercent;percent.textContent=lastPercent+'%';
      phase.textContent=cancelRequested?'Cancelando o cálculo…':pending?'Preparando o cálculo no Orca…':calculation?.phase||message||'Preparando o cálculo…';
      elapsedText.textContent=duration(Math.max(0,calculation?.elapsed_seconds||0));
      estimateText.textContent=cancelRequested?'Aguardando encerramento':calculation?.estimate_exceeded?'Mais tempo que o previsto':Number.isFinite(calculation?.estimated_remaining_seconds)?estimateDuration(calculation.estimated_remaining_seconds):'Estimando…';
      cancelButton.hidden=false;cancelButton.disabled=cancelRequested;
      if(!dialog.open)dialog.showModal();
    }else if(wasActive){
      wasActive=false;
      if(completed&&!cancelRequested){title.textContent='Cálculo concluído';phase.textContent='Resultado pronto para conferir no Preview.';bar.value=100;percent.textContent='100%';estimateText.textContent='Concluído';cancelButton.disabled=true;finishTimer=setTimeout(close,500)}
      else close();
    }
  }};
}
'''
