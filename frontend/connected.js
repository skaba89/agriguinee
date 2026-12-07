"use strict";
const $=id=>document.getElementById(id);
let token=null;
function status(message){$("status").textContent=message;}
function clear(){token=null;$("workspace").hidden=true;$("login").hidden=false;$("login").reset();$("producer").reset();$("farm").reset();$("producers").replaceChildren();$("farms").replaceChildren();$("farm").elements.producer_id.replaceChildren();$("plot").reset();$("harvest").reset();$("plots").replaceChildren();$("harvests").replaceChildren();$("plot").elements.farm_id.replaceChildren();$("harvest").elements.plot_id.replaceChildren();}
async function api(path,method="GET",body){const headers={};if(token)headers.Authorization="Bearer "+token;if(body)headers["Content-Type"]="application/json";const r=await fetch("/api/v1"+path,{method,headers,body:body?JSON.stringify(body):undefined,cache:"no-store"});if(r.status===401){clear();throw Error("Connexion refusée ou session expirée.");}if(!r.ok)throw Error("Opération refusée ("+r.status+").");return r.status===204?null:r.json();}
function renderList(id,items,format){$(id).replaceChildren(...items.map(item=>{const li=document.createElement("li");li.textContent=format(item);return li;}));}
async function refresh(){const [p,f,plots,harvests]=await Promise.all([api("/producers"),api("/farms"),api("/plots"),api("/harvests")]);renderList("producers",p,x=>x.name);renderList("farms",f,x=>x.name+" · "+x.locality+" · "+x.area_hectares+" ha");$("farm").elements.producer_id.replaceChildren(...p.map(x=>new Option(x.name,x.id)));$("plot").elements.farm_id.replaceChildren(...f.map(x=>new Option(x.name,x.id)));$("harvest").elements.plot_id.replaceChildren(...plots.map(x=>new Option(x.name,x.id)));renderList("plots",plots,x=>x.name);renderList("harvests",harvests,x=>x.crop+" · "+x.quantity_kg+" kg · "+x.harvested_on);}
function task(id,handler){$(id).addEventListener("submit",async e=>{e.preventDefault();const button=e.currentTarget.querySelector("button");button.disabled=true;try{await handler(e.currentTarget);status("Opération réussie.");}catch(err){status(err.message);}finally{button.disabled=false;}});}
task("login",async form=>{const data=Object.fromEntries(new FormData(form));try{const result=await api("/auth/login","POST",data);token=result.access_token;await refresh();$("login").hidden=true;$("workspace").hidden=false;}catch(e){clear();throw e;}finally{form.elements.password.value="";}});
task("producer",async form=>{await api("/producers","POST",Object.fromEntries(new FormData(form)));form.reset();await refresh();});
task("farm",async form=>{const data=Object.fromEntries(new FormData(form));data.area_hectares=Number(data.area_hectares);await api("/farms","POST",data);form.reset();await refresh();});
$("refresh").addEventListener("click",()=>refresh().catch(e=>status(e.message)));
$("logout").addEventListener("click",async()=>{try{await api("/auth/logout","POST");status("Session révoquée.");}catch(e){status("Déconnexion locale ; révocation non confirmée.");}finally{clear();}});

task("plot",async form=>{const data=Object.fromEntries(new FormData(form));try{data.geometry=JSON.parse(data.geometry);}catch{throw Error("GeoJSON invalide.");}await api("/plots","POST",data);form.reset();await refresh();});
task("harvest",async form=>{await api("/harvests","POST",Object.fromEntries(new FormData(form)));form.reset();await refresh();});
