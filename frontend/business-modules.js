"use strict";
// This classic script shares the private connected workspace, never persists tokens.
const businessForms=["cooperative","affiliation","herd","listing","observation","trace-batch","trace-event"];
const businessLists=["cooperative-list","herd-list","listing-list","observation-list","batch-list","event-list"];
function clearBusiness(){
  for(const id of businessForms){const form=$(id);form.reset();for(const select of form.querySelectorAll("select[data-dynamic]"))select.replaceChildren();}
  for(const id of businessLists)$(id).replaceChildren();
}
function businessList(id,items,format){$(id).replaceChildren(...items.map(item=>{const li=document.createElement("li");li.textContent=format(item);return li;}));}
function choices(id,name,rows,label){const select=$(id).elements[name];const old=select.value;select.replaceChildren(...rows.map(row=>new Option(label(row),row.id)));if(rows.some(row=>row.id===old))select.value=old;}
async function refreshBusiness(){
  const activeToken=token;
  if(!activeToken)return;
  const [coops,herds,listings,observations,batches,producers,farms,harvests]=await Promise.all(["/cooperatives","/herds","/market/listings","/market/observations","/trace/batches","/producers","/farms","/harvests"].map(p=>api(p)));
  if(token!==activeToken)return;
  businessList("cooperative-list",coops,x=>x.name+" · "+x.locality);
  businessList("herd-list",herds,x=>x.species+" · "+x.animal_count+" animaux");
  businessList("listing-list",listings,x=>x.title+" · "+x.quantity_kg+" kg · "+x.price_gnf_per_kg+" GNF/kg · "+x.status);
  businessList("observation-list",observations,x=>x.product+" · "+x.market_name+" · "+x.price_per_kg+" "+x.currency_code+"/kg · "+x.observed_on+" · Source : "+x.source_reference);
  businessList("batch-list",batches,x=>x.id);
  choices("affiliation","cooperative_id",coops,x=>x.name);
  choices("affiliation","producer_id",producers,x=>x.name);
  choices("herd","farm_id",farms,x=>x.name);
  choices("listing","harvest_id",harvests,x=>x.crop+" · "+x.harvested_on);
  choices("trace-batch","harvest_id",harvests,x=>x.crop+" · "+x.harvested_on);
  choices("trace-event","batch_id",batches,x=>x.id);
}
function businessTask(id,path,transform=x=>x){
  task(id,async form=>{const activeToken=token;if(!activeToken)throw Error("Session requise.");const data=transform(Object.fromEntries(new FormData(form)));await api(typeof path==="function"?path(data):path,"POST",data);if(token!==activeToken)return;form.reset();await refresh();await refreshBusiness();});
}
businessTask("cooperative","/cooperatives");
businessTask("herd","/herds",d=>({...d,animal_count:Number(d.animal_count)}));
task("affiliation",async form=>{const activeToken=token;const d=Object.fromEntries(new FormData(form));await api("/cooperatives/"+encodeURIComponent(d.cooperative_id)+"/members","POST",{producer_id:d.producer_id});if(token===activeToken)await refreshBusiness();});
businessTask("listing","/market/listings",d=>({...d,price_gnf_per_kg:Number(d.price_gnf_per_kg)}));
businessTask("observation","/market/observations");
businessTask("trace-batch","/trace/batches");
businessTask("trace-event","/trace/events",d=>({...d,occurred_at:new Date(d.occurred_at).toISOString()}));
$("business-refresh").addEventListener("click",()=>refreshBusiness().catch(e=>status(e.message)));
$("trace-history").addEventListener("click",async()=>{const activeToken=token;try{const id=$("trace-event").elements.batch_id.value;if(!id)throw Error("Sélectionnez un lot.");const rows=await api("/trace/batches/"+encodeURIComponent(id)+"/events");if(token===activeToken)businessList("event-list",rows,x=>x.event+" · "+x.occurred_at+" · "+x.location);}catch(e){status(e.message);}});
