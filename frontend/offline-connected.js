"use strict";
let offlineScope=null,offlineBusy=false,offlineQueue=null;
async function offlineIdentity(){
  const active=token;
  const [me,queue]=await Promise.all([api("/auth/me"),import("/offline-queue.js")]);
  if(!active||token!==active)throw Error("Session modifiée.");
  offlineQueue=queue;
  offlineScope={tenant_id:me.tenant_id,user_id:me.user_id};
  $("offline-panel").hidden=me.role==="viewer";
}
function offlineClear(){
  offlineScope=null;
  offlineQueue=null;
  $("offline-panel").hidden=true;
  $("offline-producer").reset();
  $("offline-message").textContent="";
}
async function offlineAction(fn){
  if(offlineBusy)return;
  offlineBusy=true;
  const controls=[...$("offline-panel").querySelectorAll("button")];
  for(const control of controls)control.disabled=true;
  $("offline-panel").setAttribute("aria-busy","true");
  const active=token,scope=offlineScope;
  try{
    if(!active||!scope)throw Error("Session requise.");
    const q=offlineQueue;
    if(!q)throw Error("Module hors connexion non initialisé.");
    if(token!==active||offlineScope!==scope)return;
    await fn(q,scope,active);
  }catch(e){if(token===active)$("offline-message").textContent=e.message;}
  finally{
    offlineBusy=false;
    for(const control of controls)control.disabled=false;
    $("offline-panel").setAttribute("aria-busy","false");
  }
}
$("offline-producer").addEventListener("submit",e=>{
  e.preventDefault();
  const name=e.currentTarget.elements.name.value;
  offlineAction(async(q,scope,active)=>{
    await q.enqueueProducer(scope,name);
    if(token!==active)return;
    $("offline-producer").reset();
    $("offline-message").textContent="Opération locale enregistrée. Synchronisation nécessaire.";
  });
});
$("offline-send").addEventListener("click",()=>offlineAction(async(q,scope,active)=>{
  const rows=await q.pending(scope);
  let count=0;
  for(const row of rows){
    if(token!==active||offlineScope!==scope)return;
    const {tenant_id,user_id,...operation}=row;
    const result=await api("/offline/operations","POST",operation);
    if(result.operation_id!==operation.operation_id||!result.producer_id)throw Error("Confirmation invalide.");
    await q.removeAcknowledged(scope,operation.operation_id);
    count++;
  }
  if(token===active){
    $("offline-message").textContent=count+" opération(s) acquittée(s). Actualisation en cours.";
    try{await refresh();await refreshBusiness();}
    catch(e){if(token===active)$("offline-message").textContent=count+" opération(s) synchronisée(s). Actualisation non confirmée.";return;}
    if(token===active)$("offline-message").textContent=count+" opération(s) synchronisée(s).";
  }
}));
$("offline-discard").addEventListener("click",()=>offlineAction(async(q,scope,active)=>{
  if(!window.confirm("Supprimer les opérations locales non synchronisées ?"))return;
  await q.clearScope(scope);
  if(token===active)$("offline-message").textContent="File locale supprimée.";
}));
