"use strict";
const records=JSON.parse(document.getElementById("records").textContent);
const $=s=>document.querySelector(s);
const norm=s=>String(s||"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
const search=$("#search"), year=$("#year"), mode=$("#mode"), prog=$("#program"), sort=$("#sort"), list=$("#list"), empty=$("#empty");
function filter(){
  const terms=norm(search.value).trim().split(/\s+/).filter(Boolean);
  const result=records.filter(r=> (!year.value||r.anio===year.value)&&(!mode.value||r.modalidad===mode.value)&&(!prog.value||r.licenciatura===prog.value)&&terms.every(t=>norm([r.titulo,r.autores,r.asesor,r.resumen,r.palabras_clave,r.licenciatura].join(" ")).includes(t)));
  result.sort((a,b)=>sort.value==="title"?a.titulo.localeCompare(b.titulo,"es"):sort.value==="old"?a.anio.localeCompare(b.anio):b.anio.localeCompare(a.anio));
  list.replaceChildren();
  for(const r of result){
    const item=document.createElement("article");item.className="item";
    const meta=document.createElement("div");meta.className="meta";meta.textContent=r.modalidad+" · "+r.anio;item.append(meta);
    const heading=document.createElement("h3"), link=document.createElement("a");link.href="trabajos/"+encodeURIComponent(r.id)+"/";link.textContent=r.titulo;heading.append(link);item.append(heading);
    const author=document.createElement("p");author.textContent=r.autores.replaceAll(";","; ");item.append(author);
    const program=document.createElement("div");program.className="meta";program.textContent=r.licenciatura;item.append(program);
    list.append(item);
  }
  $("#count").textContent=result.length===1?"1 trabajo":result.length+" trabajos";
  empty.hidden=result.length!==0;$("#empty-title").textContent=records.length?"No se encontraron trabajos":"El catálogo está en preparación";
  $("#empty-text").textContent=records.length?"Prueba con otra búsqueda o modifica los filtros.":"Los trabajos aprobados para publicación aparecerán aquí cuando la Escuela incorpore sus primeros registros.";
  $("#clear-empty").hidden=!records.length;
  document.querySelectorAll(".program").forEach(b=>b.classList.toggle("active",b.dataset.program===prog.value));
  const params=new URLSearchParams();[["q",search],["anio",year],["modalidad",mode],["licenciatura",prog],["orden",sort]].forEach(([k,e])=>{if(e.value)params.set(k,e.value)});try{history.replaceState(null,"",location.pathname+(params.size?"?"+params:""))}catch(e){}
  return result;
}
function clear(){search.value=year.value=mode.value=prog.value=sort.value="";filter()}
const params=new URLSearchParams(location.search);
[["q",search],["anio",year],["modalidad",mode],["licenciatura",prog],["orden",sort]].forEach(([k,e])=>{if(params.has(k))e.value=params.get(k)});
[search,year,mode,prog,sort].forEach(e=>e.addEventListener("input",filter));
document.querySelectorAll(".program").forEach(b=>b.addEventListener("click",()=>{prog.value=b.dataset.program;filter()}));
$("#clear").addEventListener("click",clear);$("#clear-empty").addEventListener("click",clear);
$("#export").addEventListener("click",()=>{const columns=["id","titulo","autores","licenciatura","modalidad","anio","asesor","resumen","palabras_clave","pdf_url","licencia"];const cell=x=>'"'+String(x||"").replace(/^[=+@\-]/,"'$&").replaceAll('"','""')+'"';const csv=columns.join(",")+"\r\n"+filter().map(r=>columns.map(k=>cell(r[k])).join(",")).join("\r\n");const a=document.createElement("a");a.href=URL.createObjectURL(new Blob(["\uFEFF",csv],{type:"text/csv;charset=utf-8"}));a.download="trabajos-enft.csv";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)});
filter();
