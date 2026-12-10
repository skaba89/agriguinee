"use strict";
// Pilot helper only. Never persist bearer tokens or passwords.
const DB_NAME="agri360-offline-pilot";
function openQueue(){
  return new Promise((resolve,reject)=>{
    const req=indexedDB.open(DB_NAME,1);
    req.onupgradeneeded=()=>req.result.createObjectStore("operations",{keyPath:["tenant_id","user_id","operation_id"]});
    req.onsuccess=()=>resolve(req.result);
    req.onerror=()=>reject(req.error);
  });
}
async function transact(mode,fn){
  const db=await openQueue();
  try{return await new Promise((resolve,reject)=>{
    const tx=db.transaction("operations",mode);
    let req;
    try{req=fn(tx.objectStore("operations"));}catch(e){tx.abort();reject(e);return;}
    tx.oncomplete=()=>resolve(req.result);
    tx.onerror=()=>reject(tx.error);
    tx.onabort=()=>reject(tx.error||Error("Queue transaction aborted"));
  });}finally{db.close();}
}
export async function enqueueProducer(scope,name){
  name=name.trim();
  if(!scope.tenant_id||!scope.user_id||!name||name.length>150)throw Error("Invalid operation");
  const operation={operation_id:crypto.randomUUID(),created_at:new Date().toISOString(),resource:"producer",action:"create",payload:{name}};
  await transact("readwrite",store=>store.add({...operation,tenant_id:scope.tenant_id,user_id:scope.user_id}));
  return operation.operation_id;
}
export async function pending(scope){
  return transact("readonly",store=>store.getAll(IDBKeyRange.bound([scope.tenant_id,scope.user_id,""],[scope.tenant_id,scope.user_id,"\uffff"])));
}
export async function removeAcknowledged(scope,id){
  return transact("readwrite",store=>store.delete([scope.tenant_id,scope.user_id,id]));
}
export async function clearScope(scope){
  const rows=await pending(scope);
  for(const row of rows)await removeAcknowledged(scope,row.operation_id);
}
