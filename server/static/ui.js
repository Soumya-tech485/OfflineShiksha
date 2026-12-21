(function(){
var d=document,r=d.documentElement;
var pref=localStorage.getItem("os-theme")||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light");
r.setAttribute("data-theme",pref);
function meta(){var m=d.querySelector('meta[name=theme-color]');if(m)m.setAttribute("content",pref==="dark"?"#0a0e1c":"#4f46e5");}
meta();
if(!d.getElementById("ui-topbar")){
 var L=[["/","Dashboard"],["/learn","Library"],["/student","Student"],["/review","Review"],["/author","Author"],["/delta","Updates"],["/bench","Device Lab"]];
 var nav=L.map(function(x){return '<a href="'+x[0]+'"'+(location.pathname===x[0]?' class="active"':'')+'>'+x[1]+"</a>";}).join("");
 var b=d.createElement("header");b.id="ui-topbar";b.className="ui-topbar";
 b.innerHTML='<span class="ui-brand"><span class="ui-logo"><svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"><path d="M2 4h7a3 3 0 0 1 3 3v13a2 2 0 0 0-2-2H2z"/><path d="M22 4h-7a3 3 0 0 0-3 3v13a2 2 0 0 1 2-2h8z"/></svg></span>OfflineShiksha</span><nav class="ui-nav">'+nav+'</nav><span class="ui-dot" id="ui-net" title="online"></span><button class="ui-btn" id="ui-theme" aria-label="Toggle theme"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>';
 d.body.prepend(b);
 d.getElementById("ui-theme").onclick=function(){pref=(r.getAttribute("data-theme")==="dark")?"light":"dark";r.setAttribute("data-theme",pref);localStorage.setItem("os-theme",pref);meta();};
 var dot=d.getElementById("ui-net");
 function net(){var on=navigator.onLine;dot.className="ui-dot"+(on?"":" off");dot.title=on?"online":"offline";}
 addEventListener("online",net);addEventListener("offline",net);net();
}
window.uiToast=function(m){var t=d.createElement("div");t.className="ui-toast";t.textContent=m;d.body.appendChild(t);setTimeout(function(){t.remove();},3000);};
requestAnimationFrame(function(){d.body.classList.add("ui-ready");});
})();
