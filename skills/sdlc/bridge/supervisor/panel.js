"use strict";
const $=s=>document.querySelector(s);
const key=location.hash.slice(1)||sessionStorage.getItem("key");
history.replaceState(null,"","/");if(key)sessionStorage.setItem("key",key);
const fmt=n=>n.toLocaleString("vi-VN");
const date=t=>new Date(t*1000).toLocaleString("vi-VN");
function el(tag,text){const x=document.createElement(tag);x.textContent=text;return x}
async function api(...args){
 const r=await fetch("/api",{method:"POST",headers:{Authorization:"Bearer "+key},body:JSON.stringify(args)});
 if(!r.ok)throw Error(r.status===403?"Mở lại liên kết riêng từ terminal.":"Không thể thực hiện. Kiểm tra trạng thái trong CLI.");
 return r.json()
}
let page="jobs",state,rows=[];
function error(e){$("#error").textContent=e.message}
function button(title,action){const b=el("button",title);b.onclick=async()=>{b.disabled=true;try{await action()}catch(e){error(e)}finally{b.disabled=false}};return b}
async function view(id){
 const d=await api("inspect",id),out=await api("output",id);
 $("#details").textContent=JSON.stringify({d,out},null,2);
 $("#task").textContent=id;const a=$("#actions");a.replaceChildren();
 function action(title,...args){a.append(button(title,async()=>{
  if(!confirm(title+" · "+id+"?"))return;
  if(args[0]==="review"){const reason=prompt("Lý do đánh giá");if(!reason)return;args.push(reason)}
  $("dialog").close();await api(...args);await refresh()
 }))}
 if(["WAITING_APPROVAL","PAUSED","STALE"].includes(d.state))action("Duyệt phiên bản này","approve",id,d.basis);
 if(["READY","WAITING_QUOTA","WAITING_BUDGET"].includes(d.state))action("Tạm dừng","pause",id);
 if(d.state==="COMPLETED"){action("Chấp nhận đề xuất","review",id,"accept");action("Từ chối","review",id,"reject")}
 $("dialog").showModal()
}
function render(){
 const list=$("#list");list.replaceChildren();
 for(const [name,desc,status,id] of rows){
  if(![name,desc,status].join(" ").toLowerCase().includes($("#search").value.toLowerCase()))continue;
  const x=el("div","");x.className="line";const badge=el("em",status);
  if(/WAIT|UNKNOWN|STALE|STOP|PAUSED|NEEDS|LIMIT/.test(status))badge.className="warn";
  x.append(el("b",name),el("label",desc),badge);
  if(id)x.append(button("Chi tiết",()=>view(id)));list.append(x)
 }
 if(!list.children.length){const x=el("div","Chưa có dữ liệu phù hợp.");x.className="line";list.append(x)}
}
let seq=0;
async function refresh(){
 const version=++seq,tab=page;
 const [data,m,extra]=await Promise.all([api("status"),api("metrics"),tab==="agents"?api("agents"):tab==="events"?api("history"):null]);
 if(version!==seq)return;state=data;const {account:a,project:p}=data;
 $("#sync").textContent="Đã cập nhật · "+new Date().toLocaleTimeString("vi-VN");
 $("#project").textContent=p.root.split(/[\\/]/).pop();
 $("#model").textContent=a.provider+" / "+a.model+" · "+a.name;
 $("#toggle").textContent=p.stopped?"Cho phép cấp việc":"Dừng cấp việc";
 $("#cards").replaceChildren();
 function card(title,value,hint,n,total){let x=el("article","");x.append(el("label",title),el("strong",value),el("label",hint));
 if(total){let bar=el("progress","");bar.max=total;bar.value=n;bar.setAttribute("aria-label",title);x.append(bar)}$("#cards").append(x)}
 card("Hoàn thành",data.completed+" / "+data.total,m.alerts.length+" mục cần chú ý",data.completed,data.total);
 card("Token dự án",fmt(p.spent),fmt(p.reserved)+" giữ chỗ / "+fmt(p.cap),p.spent+p.reserved,p.cap);
 card("Quota tài khoản",a.stopped?"STOPPED":a.quota,a.reset?date(a.reset):"Chưa có mốc reset");
 card("Dự báo còn cần",fmt(m.estimated_remaining_tokens),"token · theo lịch sử hoặc dự toán");
 $("#title").textContent=({jobs:"Hàng đợi",usage:"Theo skill và cửa sổ",events:"Sự kiện gần nhất",agents:"Phân công"})[tab];
 if(tab==="jobs")rows=data.jobs.map(j=>[j.id,j.skill+" · "+j.step+"/"+j.total+(j.blockedBy.length?" · chờ "+j.blockedBy.join(", "):""),j.state,j.id]);
 if(tab==="events")rows=extra.map(e=>[e.job||"Hệ thống",date(e.at)+" · "+e.reason,e.after||"CONTROL"]);
 if(tab==="agents")rows=extra.map(r=>[r.name,r.model+" · "+JSON.parse(r.skills).join(", "),r.enabled?"ON":"OFF"]);
 if(tab==="usage")rows=[...m.windows.map(w=>[w.seconds+" s",w.calls+"/"+w.call_cap+" lượt",w.tokens+"/"+w.token_cap+" tokens"]),...Object.entries(m.skills).map(([k,v])=>[k,v.successful+" đạt · "+v.retries+" lần khác · "+v.cost+" µUSD",fmt(v.tokens)+" tokens"])];
 render()
}
$("nav").onclick=e=>{if(e.target.dataset.page){page=e.target.dataset.page;$("#search").value="";$("nav .active").classList.remove("active");e.target.classList.add("active");refresh().catch(error)}};
$("#toggle").onclick=async()=>{if(state&&confirm($("#toggle").textContent+"?"))try{await api(state.project.stopped?"start":"stop");await refresh()}catch(e){error(e)}};
$("#close").onclick=()=>$("dialog").close();$("#search").oninput=render;
refresh().catch(error);setInterval(()=>refresh().catch(error),5000);
