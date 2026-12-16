(() => {
  const charts = new Map();
  let seq = 0;
  const W = 780, colors = ["#245b84", "#73899a", "#9daab4", "#c0c8ce"];
  const classColors = {"gold-series":"var(--gold)","silver-series":"var(--silver)","crypto-series":"#845e9c","blue":"#245b84","gray-1":"#71899a"};
  const seriesColor = (s,i) => s.color || classColors[s.className] || colors[i%colors.length];
  const fmt = (n, d) => new Intl.NumberFormat("en-US", {minimumFractionDigits:d, maximumFractionDigits:d}).format(n);
  const stamp = x => {
    if (typeof x === "number") return x;
    const s = String(x || "");
    const n = Date.parse(/^\d{4}-\d{2}-\d{2}$/.test(s) ? s + "T12:00:00Z" : s);
    return Number.isFinite(n) ? n : null;
  };
  const esc = s => String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const dateLabel = (x, range) => {
    const n = stamp(x); if (n === null) return String(x || "");
    const opts = range > 7776000000 ? {month:"short",year:"2-digit",timeZone:"UTC"} : {month:"short",day:"numeric",timeZone:"UTC"};
    return new Intl.DateTimeFormat("en-US", opts).format(new Date(n));
  };
  const dateDetail = x => {
    const n = stamp(x); if (n === null) return String(x || "");
    const opts = typeof x === "number" || String(x).includes("T")
      ? {year:"numeric",month:"short",day:"numeric",hour:"numeric",minute:"2-digit",timeZoneName:"short"}
      : {dateStyle:"medium",timeZone:"UTC"};
    return new Intl.DateTimeFormat("en-US", opts).format(new Date(n));
  };
  function lineChart(series, opts={}) {
    const all = series.flatMap(s => s.values.filter(v => Number.isFinite(v.y)).map(v => v.y));
    if (!all.length) return '<div class="empty-state"><strong>No verified observations yet.</strong></div>';
    const h=opts.height||220, left=50, right=16, top=16, bottom=opts.labels===false?14:34;
    const stamps=series.flatMap(s=>s.values.map(v=>stamp(v.x)).filter(Number.isFinite));
    const timed=!opts.categorical && stamps.length>0 && series[0].values.some(v=>stamp(v.x)!==null);
    const minX=timed?Math.min(...stamps):0, maxX=timed?Math.max(...stamps):Math.max(1,...series.map(s=>s.values.length-1)), spanX=maxX-minX||1;
    const min=Math.min(...all,opts.zero?0:Infinity), max=Math.max(...all,opts.zero?0:-Infinity), span=max-min||1;
    const x=v=>left+(W-left-right)*(timed?((stamp(v)??minX)-minX)/spanX:Number(v)/Math.max(1,maxX));
    const y=v=>top+(max-v)*(h-top-bottom)/span;
    const id="chart-"+(++seq), plot={w:W,h,left,right,top,bottom}, data={series,plot,x,y,timed,opts};
    charts.set(id,data);
    let out='<svg class="chart inspectable-chart" data-chart-id="'+id+'" viewBox="0 0 '+W+' '+h+'" role="img" aria-label="'+esc(series.map(s=>s.name).join(", "))+'">';
    for(let i=0;i<4;i++){const v=min+span*i/3, yy=y(v);out+='<line class="gridline" x1="'+left+'" x2="'+(W-right)+'" y1="'+yy+'" y2="'+yy+'"/><text class="axis-label" x="'+(left-7)+'" y="'+(yy+4)+'" text-anchor="end">'+fmt(v,opts.digits??2)+(opts.suffix||"")+'</text>';}
    if(opts.zero&&min<0&&max>0)out+='<line class="zero-line" x1="'+left+'" x2="'+(W-right)+'" y1="'+y(0)+'" y2="'+y(0)+'"/>';
    series.forEach((s,i)=>{const vals=s.values.filter(v=>Number.isFinite(v.y));if(!vals.length)return;let pts;if(opts.step){pts=vals.flatMap((v,j)=>j===0?[x(v.x)+','+y(v.y)]:[x(v.x)+','+y(vals[j-1].y),x(v.x)+','+y(v.y)]).join(' ');}else pts=vals.map(v=>x(v.x)+','+y(v.y)).join(' ');const c=seriesColor(s,i);out+='<polyline data-series-index="'+i+'" class="series-line '+esc(s.className||'')+'" style="stroke:'+c+';opacity:'+(s.opacity??1)+';fill:none" points="'+pts+'" fill="none" stroke="'+c+'" stroke-width="'+(s.width||2.3)+'"'+(s.dash?' stroke-dasharray="'+esc(s.dash)+'"':'')+'/>';});
    if(opts.tickLabels){opts.tickLabels.forEach(t=>{if(t.label)out+='<text class="axis-label maturity-label" x="'+x(t.x)+'" y="'+(h-7)+'" text-anchor="middle">'+esc(t.label)+'</text>';});}
    else if(opts.labels!==false){const a=series[0].values.filter(v=>Number.isFinite(v.y)), count=Math.min(5,a.length);for(let i=0;i<count;i++){const p=a[Math.round(i*(a.length-1)/Math.max(1,count-1))];out+='<text class="axis-label" x="'+x(p.x)+'" y="'+(h-7)+'" text-anchor="'+(i===0?'start':i===count-1?'end':'middle')+'">'+esc(dateLabel(p.x,spanX))+'</text>';}}
    out+='<g class="inspect-layer" aria-hidden="true"><line class="inspect-guide" x1="0" x2="0" y1="'+top+'" y2="'+(h-bottom)+'"/><g class="inspect-points"></g><g class="inspect-tip"><rect x="0" y="0" width="290" height="90" rx="5"/><text x="8" y="15"></text></g></g><rect class="inspect-hit" x="'+left+'" y="'+top+'" width="'+(W-left-right)+'" height="'+(h-top-bottom)+'" fill="transparent" tabindex="0" role="slider" aria-label="Chart data cursor. Use arrow keys to inspect actual observations." aria-valuetext="No observation selected"/></svg>';
    const legend=series.length>1&&opts.legend!==false?'<div id="chart-legend-'+id+'" class="chart-legend" role="group" aria-label="Toggle chart series">'+series.map((s,i)=>'<button type="button" class="chart-legend-item" data-series-toggle="'+i+'" aria-pressed="true"><svg aria-hidden="true" viewBox="0 0 22 8"><line x1="1" y1="4" x2="21" y2="4" stroke="'+esc(seriesColor(s,i))+'" stroke-width="2"'+(s.dash?' stroke-dasharray="'+esc(s.dash)+'"':'')+'/></svg><span>'+esc(s.name)+'</span></button>').join('')+'</div>':'';
    return out.replace("</svg>", '</svg>'+legend+'<div id="inspect-'+id+'" class="chart-inspection-output" aria-live="polite"></div>');
  }
  function attach(root) {
    root.querySelectorAll("svg[data-chart-id]:not([data-ready])").forEach(svg=>{
      const d=charts.get(svg.dataset.chartId); if(!d)return; svg.dataset.ready="1";
      const hit=svg.querySelector(".inspect-hit"), guide=svg.querySelector(".inspect-guide"), tip=svg.querySelector(".inspect-tip"), rect=tip.querySelector("rect"), text=tip.querySelector("text"), dots=svg.querySelector(".inspect-points"), output=svg.parentElement.querySelector("#inspect-"+svg.dataset.chartId), legend=svg.parentElement.querySelector("#chart-legend-"+svg.dataset.chartId), hidden=new Set();
      const candidates=d.series[0].values.filter(v=>Number.isFinite(v.y)); let selected=-1,pinned=false;
      function show(i,pin){if(!candidates.length)return;selected=Math.max(0,Math.min(candidates.length-1,i));if(pin)pinned=true;
        const anchor=candidates[selected], xx=d.x(anchor.x);guide.setAttribute("x1",xx);guide.setAttribute("x2",xx);guide.style.display="";
        dots.replaceChildren();let rows=[];
        d.series.forEach((s,si)=>{if(hidden.has(si))return;let p;if(d.timed&&stamp(anchor.x)!==null){p=s.values.filter(v=>Number.isFinite(v.y)).reduce((best,v)=>!best||Math.abs(stamp(v.x)-stamp(anchor.x))<Math.abs(stamp(best.x)-stamp(anchor.x))?v:best,null);}else p=s.values.find(v=>v.x===anchor.x);
          if(!p||!Number.isFinite(p.y))return;const c=seriesColor(s,si);dots.insertAdjacentHTML("beforeend",'<circle class="inspect-point" cx="'+d.x(p.x)+'" cy="'+d.y(p.y)+'" r="4.5" fill="'+c+'"/>');
          let val=fmt(p.y,s.digits??d.opts.digits??2)+(s.suffix??d.opts.suffix??"");let line=s.name+": "+val;
          if(s.compareTo){const base=d.series.find(t=>t.name===s.compareTo),b=base?.values.find(v=>v.x===p.x&&Number.isFinite(v.y));if(b)line+=" ("+((p.y-b.y)>0?"+":"")+fmt((p.y-b.y)*(s.bpScale||1),1)+" "+(s.bpLabel||"bp")+")";}
          if(s.name==="Latest"&&p.date)line+=" · as of "+p.date;
          if(p.detail)line+=" · "+p.detail;rows.push({name:s.name,value:p.y,line});
        });
        const lines=[d.opts.categorical?(anchor.detail||"Observation"):dateDetail(anchor.date??anchor.x),...rows.map(r=>r.line)], tx=Math.min(d.plot.w-294,Math.max(d.plot.left+4,xx+12));
        tip.setAttribute("transform","translate("+tx+" "+(d.plot.top+4)+")");const visible=lines.slice(0,6);rect.setAttribute("height",String(visible.length*15+10));text.replaceChildren();
        visible.forEach((line,j)=>text.insertAdjacentHTML("beforeend",'<tspan x="8" y="'+(15+j*15)+'">'+esc(line)+'</tspan>'));
        if(output)output.innerHTML=lines.map(line=>'<div>'+esc(line)+'</div>').join("");
        tip.style.display="";hit.setAttribute("aria-valuetext",lines.join(". "));
      }
      function hide(){if(pinned)return;guide.style.display="none";tip.style.display="none";dots.replaceChildren();if(output)output.replaceChildren();hit.setAttribute("aria-valuetext","No observation selected");}
      function nearest(e){const box=svg.getBoundingClientRect(),px=(e.clientX-box.left)*d.plot.w/box.width;let best=0,dist=Infinity;candidates.forEach((p,i)=>{const q=Math.abs(d.x(p.x)-px);if(q<dist){best=i;dist=q;}});return best;}
      hit.addEventListener("pointermove",e=>{if(e.pointerType!=="touch")pinned=false;show(nearest(e));});
      hit.addEventListener("pointerdown",e=>{if(e.pointerType==="touch"){const i=nearest(e);if(pinned&&i===selected){pinned=false;hide();}else show(i,true);}});
      hit.addEventListener("pointerleave",hide);hit.addEventListener("pointercancel",()=>{pinned=false;hide();});
      hit.addEventListener("keydown",e=>{if(e.key==="Escape"){pinned=false;hide();return;}if(["ArrowLeft","ArrowRight","Home","End"].includes(e.key)){e.preventDefault();pinned=true;show(e.key==="Home"?0:e.key==="End"?candidates.length-1:selected<0?0:selected+(e.key==="ArrowRight"?1:-1),true);}});
      legend?.querySelectorAll("[data-series-toggle]").forEach(button=>button.addEventListener("click",()=>{const i=Number(button.dataset.seriesToggle),line=svg.querySelector('[data-series-index="'+i+'"]'),pressed=button.getAttribute("aria-pressed")==="true";button.setAttribute("aria-pressed",String(!pressed));if(pressed)hidden.add(i);else hidden.delete(i);if(line)line.style.display=pressed?"none":"";if(selected>=0&&pinned)show(selected,true);}));
    });
  }
  window.MacroCharts={lineChart,attach};
})();
