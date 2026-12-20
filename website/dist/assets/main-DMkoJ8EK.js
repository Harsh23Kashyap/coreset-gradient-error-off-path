(function(){const s=document.createElement("link").relList;if(s&&s.supports&&s.supports("modulepreload"))return;for(const o of document.querySelectorAll('link[rel="modulepreload"]'))u(o);new MutationObserver(o=>{for(const r of o)if(r.type==="childList")for(const a of r.addedNodes)a.tagName==="LINK"&&a.rel==="modulepreload"&&u(a)}).observe(document,{childList:!0,subtree:!0});function i(o){const r={};return o.integrity&&(r.integrity=o.integrity),o.referrerPolicy&&(r.referrerPolicy=o.referrerPolicy),o.crossOrigin==="use-credentials"?r.credentials="include":o.crossOrigin==="anonymous"?r.credentials="omit":r.credentials="same-origin",r}function u(o){if(o.ep)return;o.ep=!0;const r=i(o);fetch(o.href,r)}})();async function z(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const s=await e.json();if(s.schema!==1||!Array.isArray(s.claims))throw new Error("unexpected data shape");return s}function H(e,s,i,u){const o={schema:1,package_version:i.package_version,data_sha256:i.data_sha256,claim_ids:u,exported_at:new Date().toISOString(),...s},r=new Blob([JSON.stringify(o,null,1)],{type:"application/json"}),a=document.createElement("a");a.href=URL.createObjectURL(r),a.download=e,a.click(),URL.revokeObjectURL(a.href)}const _=window.matchMedia("(prefers-reduced-motion: reduce)");class U{constructor(s,i,u,o){this.steps=s,this.intervalMs=i,this.onStep=u,this.onState=o,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(_.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(s){this.step=Math.max(0,Math.min(s,this.steps-1)),this.onStep(this.step)}stop(s){window.clearInterval(this.timer),this.timer=void 0,this.onState(s)}}function J(e,s){try{const i=localStorage.getItem(e);if(!i)return s;const u=JSON.parse(i);return typeof u=="object"&&u!==null?{...s,...u}:s}catch{return s}}function K(e,s){try{localStorage.setItem(e,JSON.stringify(s))}catch{}}const G="study-028-prefs",D={stratified:"class-stratified random subsets",uniform:"uniform random subsets, as in the paper"},V={stratified:["C1","C2","C5","C9","C12"],uniform:["C6","C9","C12"]},C=document.querySelector("#status"),P=document.querySelector("#error"),c=document.querySelector("#app"),M=e=>e.replace(/[&<>"']/g,s=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[s]),b=e=>e.toFixed(3),h=e=>Math.round(e*10)/10;function N(e,s){const i=e.claims.find(u=>u.id===s);if(!i)throw new Error(`claim ${s} missing`);return i}function m(e,s){const i=N(e,s);return`<p class="claim" data-claim="${i.id}">${M(i.text)} <span class="evidence">(${M(i.label)})</span></p>`}function X(e,s,i,u,o,r){const a=h(.8125*r),v=o-5.2*a<14*a,x=h(v?2.2*a:5.2*a),O=h(1.2*a),y=h(v?1.35*a:2.4*a),$=h(v?1.6*a:.6*a),E=$+e.length*y,L=h(E+2.2*a),I=e.flatMap(n=>[n.stratified.on_ratio,n.stratified.off_ratio,n.uniform.on_ratio,n.uniform.off_ratio]),w=Math.log10(Math.min(...I)*.85),A=Math.log10(Math.max(1,...I)*1.12),g=n=>h(x+(Math.log10(n)-w)/(A-w)*(o-x-O)),f=[];for(const n of[1,.5,.3,.2,.1])Math.log10(n)<w||Math.log10(n)>A||f.length&&g(f[f.length-1])-g(n)<2.6*a||f.push(n);const q=h(Math.max(4.5,.42*a)),B=h(Math.max(4,.36*a)),R=h(Math.max(2,.14*a)),p=[];e.forEach((n,S)=>{const t=$+S*y;n.block===i?p.push(`<rect class="band-a" x="0" y="${t}" width="${o}" height="${y}" rx="4"/>`):n.block===u&&p.push(`<rect class="band-b" x="0.5" y="${t+.5}" width="${o-1}" height="${y-1}" rx="4"/>`)}),v&&p.push(`<text class="row-label" x="0" y="${h($-.5*a)}">block</text>`);for(const n of f)p.push(`<line class="${n===1?"rule-one":"grid"}" x1="${g(n)}" x2="${g(n)}" y1="${$}" y2="${E}"/>`),p.push(`<text class="tick" x="${g(n)}" y="${h(E+1.5*a)}" text-anchor="middle">${n}</text>`);return e.forEach((n,S)=>{const t=$+S*y,d=h(t+y/2),l=n[s];p.push(`<text class="row-label" x="${h(x-.6*a)}" y="${h(d+.35*a)}" text-anchor="end">${v?n.block:`block ${n.block}`}</text>`),p.push(`<line class="tether" x1="${g(l.on_ratio)}" x2="${g(l.off_ratio)}" y1="${d}" y2="${d}" stroke-width="${R}"/>`),p.push(`<circle class="on" cx="${g(l.on_ratio)}" cy="${d}" r="${q}"/>`),p.push(`<circle class="off" cx="${g(l.off_ratio)}" cy="${d}" r="${B}" stroke-width="${R}"/>`)}),`<svg viewBox="0 0 ${o} ${L}" width="${o}" height="${L}" font-size="${a}" role="img" aria-labelledby="rail-title rail-desc"><title id="rail-title">Tether rail for every held-out block</title><desc id="rail-desc">For each block, a filled dot marks CRAIG's error ratio on the SGD path and an open ring marks the ratio at random points of the same norms, against ${M(D[s])}. In every block the ring sits left of the dot.</desc>${p.join("")}</svg>`}function T(e){return e==="on"?'<svg class="mark" viewBox="0 0 16 16" aria-hidden="true"><circle class="on" cx="8" cy="8" r="5.5"/></svg>':'<svg class="mark" viewBox="0 0 16 16" aria-hidden="true"><circle class="off" cx="8" cy="8" r="5" stroke-width="2.25"/></svg>'}function Y(e){if(!Array.isArray(e.blocks)||e.blocks.length===0)throw new Error("no blocks");const s=e.blocks,i=s.map(t=>t.block);let o=J(G,{control:"stratified"}).control==="uniform"?"uniform":"stratified",r=i.includes(e.example_block)?e.example_block:i[0],a=null;const v=s.find(t=>t.block===e.example_block)??s[0],x=i.map(t=>`<option value="${t}">Block ${t}</option>`).join(""),O=N(e,"C1");c.innerHTML=`
  <div class="wrap">
    <section class="hero" aria-labelledby="question">
      <div class="hero-text">
        <h1 id="question">CRAIG beyond the training path</h1>
        <p class="lede">Figure 2 of the CRAIG paper checks its weighted subset's gradient error only along one SGD path. We also checked random points of the same norms.</p>
        <p class="opening-action"><button id="go-inspect" class="btn btn-primary" type="button">Compare held-out blocks</button></p>
        <div class="finding">
          <h2 class="h-small">Off the path, class-stratified control, fraction 0.1</h2>
          <p class="figure-num">${M(O.display_values[0])} of ${M(O.display_values[1])} blocks</p>
          ${m(e,"C1")}
        </div>
        <div class="finding">
          <h2 class="h-small">On the SGD path, where Figure 2 measures, class-stratified control</h2>
          ${m(e,"C5")}
        </div>
        <div class="finding scope">
          <h2 class="h-small">Scope and not run</h2>
          ${m(e,"C12")}
          ${m(e,"C13")}
        </div>
        <div class="example panel">
          <h2 class="h-small">Saved example: block ${v.block}, D nearest the mean, class-stratified control</h2>
          <dl class="pair-list">
            <dt>${T("on")} On the path</dt><dd>${b(v.stratified.on_ratio)}</dd>
            <dt>${T("off")} Random points</dt><dd>${b(v.stratified.off_ratio)}</dd>
            <dt>D</dt><dd>${b(v.stratified.D)}</dd>
          </dl>
        </div>
      </div>
      <figure class="rail panel">
        <fieldset class="seg">
          <legend>Control</legend>
          <label><input type="radio" name="control" id="control-stratified" value="stratified"> <span>Class-stratified random</span></label>
          <label><input type="radio" name="control" id="control-uniform" value="uniform"> <span>Uniform random, as in the paper</span></label>
        </fieldset>
        <div id="chart-probe" class="probe" aria-hidden="true"></div>
        <div class="scroll-region chart" role="region" aria-label="Tether rail chart" tabindex="0" id="chart"></div>
        <figcaption>
          <p id="chart-caption-control"></p>
          <p class="legend"><span>${T("on")} on the SGD path</span> <span>${T("off")} random points, same norms</span></p>
          <p>Fraction 0.1. Axis: CRAIG error over control error, log scale; 1 means no better than random.</p>
        </figcaption>
      </figure>
    </section>

    <section id="inspector" aria-labelledby="inspector-h">
      <h2 id="inspector-h">Block inspector, fraction 0.1</h2>
      <p>Pick a held-out block, compare a second, download the record.</p>
      <div class="controls">
        <div class="field"><label for="block-a">Block</label><select id="block-a">${x}</select></div>
        <div class="field"><label for="block-b">Compare with</label><select id="block-b"><option value="">No second block</option>${x}</select></div>
      </div>
      <div class="playrow">
        <button id="play" class="btn" type="button">Play all blocks</button>
        <button id="reset" class="btn" type="button">Reset</button>
        <p id="playstate" aria-live="polite">Stopped</p>
      </div>
      <p id="table-hint" class="note table-hint">Scroll the table sideways to see each block’s values. Keyboard: focus the table, then use the arrow keys.</p>
      <div class="scroll-region panel" role="region" aria-labelledby="table-caption" aria-describedby="table-hint" tabindex="0">
        <table>
          <caption id="table-caption"></caption>
          <thead><tr><th scope="col">Measure</th><th scope="col" class="num" id="col-a-title"></th><th scope="col" class="num" id="col-b-title"></th></tr></thead>
          <tbody id="table-body"></tbody>
        </table>
      </div>
      <div class="export-row">
        <button id="export" class="btn btn-primary" type="button">Download this record</button>
              </div>
      <details>
        <summary>How the inspector works</summary>
        <p>Every value in the table is read from the block file named in its last row, through a build step that refuses to run unless the separate validation passed and every file hash matches. Nothing here is recomputed in the browser. The control follows the choice above the chart. The downloaded JSON carries the package version, the data sha256 and the claim ids, and <code>website/tools/check_export.py</code> compares each exported value with that file and its hash in the validation record.</p>
      </details>
    </section>


    <section aria-labelledby="paper-h">
      <h2 id="paper-h">The paper: CRAIG</h2>
      <p>CRAIG (Mirzasoleiman, Bilmes and Leskovec) picks a weighted subset whose gradient tracks the full gradient for every parameter vector (Eq. 2), using greedy facility location.</p>
      <details>
        <summary>Reproduction: what we reproduced and how close</summary>
        <h3>On the SGD path, class-stratified control, 20 held-out blocks</h3>
        ${m(e,"C5")}
        <h3>How close in size: development block, uniform control, fraction 0.1</h3>
        ${m(e,"C11")}
        <p>The ordering held. For the gap in size, the one candidate cause we can see is a difference in setup, and it is untested.</p>
      </details>
      <details>
        <summary>More on the paper's method</summary>
        <p>Each point is assigned to its closest chosen point in gradient space, and each chosen point is weighted by how many points it stands for. By the triangle inequality, the subset's gradient error is at most the sum of each point's distance to its assigned point (Section 3.1). For strongly convex losses, Theorem 2 shows that incremental gradient methods on such a subset reach a neighborhood of the optimum at the same rate as on the full data, so each pass costs less. The released code and our reimplementation select per class.</p>
      </details>
    </section>

    <section aria-labelledby="ext-h">
      <h2 id="ext-h">Our extension: off the path</h2>
      <p>Eq. 2 covers every parameter vector of bounded norm, so we added random directions scaled to the path norms, on 20 held-out ijcnn1 blocks sealed before the run.</p>
      <details>
        <summary>Primary result in full</summary>
        ${m(e,"C2")}
        <h3>Off the path against on the path, class-stratified control, fraction 0.1</h3>
        ${m(e,"C3")}
        ${m(e,"C4")}
      </details>
      <details>
        <summary>Other settings</summary>
        <h3>The paper's uniform control, fraction 0.1</h3>
        ${m(e,"C6")}
        <h3>At 10 times the path norms, and at fraction 0.3, class-stratified control</h3>
        ${m(e,"C7")}
        <h3>Mechanism check on and off the path: where the gradient sits</h3>
        ${m(e,"C8")}
      </details>
      <details id="method-details">
        <summary>Extension method</summary>
        <p>D is the log of the off-path ratio minus the log of the on-path ratio, so a negative D means CRAIG's lead over the random control grew away from the path. Each ratio divides CRAIG's largest error by the mean largest error of 20 random subsets of the same size. On-path points come from one SGD run on the full block; off-path points are standard normal directions scaled to the same norms. The hypothesis direction and its targets were sealed before the 20 cohort blocks were run.</p>
      </details>
    </section>

    <section aria-labelledby="checks-h">
      <h2 id="checks-h">Checks, limits and sources</h2>
      <details>
        <summary>Validation and rerun</summary>
        <h3>Separately implemented validation, block and cohort statistics</h3>
        ${m(e,"C9")}
        <h3>Clean rerun, same laptop and environment</h3>
        ${m(e,"C10")}
      </details>
      <details>
        <summary>Methods and limits</summary>
        <p>Theorem 2 depends on the error at the iterates of training on the CRAIG subset itself. Neither point set here measures that: the on-path points come from SGD on the full block, and the off-path points are directions training never visits. So the result says the path check in Figure 2 is not a favorable sample of the set in Eq. 2, and it says nothing about training loss or speed.</p>
        <p>Three design choices came after seeing development blocks 0 to 2 and before the seal: the direction of the hypothesis, raising the control subsets to 20, and adding the mechanism check. The 20 cohort blocks were not touched before the seal. The paper had an express read, and the released code was read, not run.</p>
      </details>
      <details>
        <summary>Evidence files</summary>
        <ul>
          <li><code>results/extension/summary.json</code>: the cohort statistics and verdicts</li>
          <li><code>results/extension-validation.json</code>: the separate validation and its planted corruptions</li>
          <li><code>results/rerun.json</code>: the clean rerun comparison</li>
          <li><code>PROTOCOL.md</code> and <code>results/freeze.json</code>: the sealed protocol and file hashes</li>
          <li><code>BASELINE_FIDELITY.md</code>: the development block baseline against Figure 2</li>
        </ul>
      </details>
      <details>
        <summary>Sources and licenses</summary>
        <ul>
          <li>Paper: Coresets for Data-efficient Training of Machine Learning Models, by Baharan Mirzasoleiman, Jeff Bilmes and Jure Leskovec, ICML, arXiv 1906.01827 (<a href="https://arxiv.org/abs/1906.01827">arXiv page</a>).</li>
          <li>Data: ijcnn1 from the binary datasets on the <a href="https://www.csie.ntu.edu.tw/~cjlin/libsvmtools/datasets/binary.html">LIBSVM page</a>.</li>
          <li>Code: the released CRAIG code has no license, so it was read and not copied; this study runs its own numpy reimplementation.</li>
          <li>Design: the review pass follows Unslop by Damir Sokolovsky, CC BY 4.0. Type is set in system faces, so no font files are bundled.</li>
        </ul>
      </details>
    </section>
  </div>`,c.hidden=!1;const y=c.querySelector("#block-a"),$=c.querySelector("#block-b"),E=c.querySelector("#chart"),L=c.querySelector("#chart-probe"),I=c.querySelector("#chart-caption-control"),w=c.querySelector("#play"),A=c.querySelector("#reset"),g=c.querySelector("#playstate");let f="stopped",q={w:0,u:0};const B=[["Ratio on the SGD path (filled dot)",t=>b(t[o].on_ratio)],["Ratio at random points (open ring)",t=>b(t[o].off_ratio)],["D, log off minus log on",t=>b(t[o].D)],["Error on the path, CRAIG / random control",t=>`${b(t[o].craig_err_on)} / ${b(t[o].random_err_on)}`],["Error at random points, CRAIG / random control",t=>`${b(t[o].craig_err_off)} / ${b(t[o].random_err_off)}`],["Top 10 percent gradient share, on / off the path",t=>`${b(t.top_decile_share_on)} / ${b(t.top_decile_share_off)}`],["Source file and sha256 prefix",t=>`<code>${M(t.source)}</code> <code>${t.source_sha256.slice(0,12)}</code>`]];function R(t){const d=Math.max(240,Math.round(L.getBoundingClientRect().width))||640,l=parseFloat(getComputedStyle(document.documentElement).fontSize)||16;!t&&d===q.w&&l===q.u||(q={w:d,u:l},E.innerHTML=X(s,o,r,a,d,l))}function p(){const t=s.find(k=>k.block===r),d=a===null?null:s.find(k=>k.block===a)??null;R(!0),I.textContent=`Control shown: ${D[o]}.`,c.querySelector("#table-caption").textContent=`Block ${t.block}${d?` compared with block ${d.block}`:""}, against ${D[o]}`,c.querySelector("#col-a-title").textContent=`Block ${t.block}`;const l=c.querySelector("#col-b-title");l.textContent=d?`Block ${d.block}`:"",l.hidden=!d,c.querySelector("#table-body").innerHTML=B.map(([k,j])=>`<tr><th scope="row">${k}</th><td class="num">${j(t)}</td>${d?`<td class="num">${j(d)}</td>`:""}</tr>`).join(""),y.value=String(r),$.value=a===null?"":String(a);for(const k of c.querySelectorAll("input[name=control]"))k.checked=k.value===o;g.textContent=f==="playing"?`Playing: block ${r}`:f==="paused"?`Paused at block ${r}`:f==="done"?`Done: showed all ${s.length} blocks`:"Stopped",w.textContent=f==="playing"?"Pause":"Play all blocks"}const n=new U(s.length,900,t=>{r=i[t],p()},t=>{f=t,p()}),S=()=>{_.matches&&n.pause(),w.hidden=_.matches,A.hidden=_.matches};_.addEventListener("change",S),S(),new ResizeObserver(()=>R(!1)).observe(L,{box:"border-box"}),y.addEventListener("change",()=>{n.pause(),r=Number(y.value),p()}),$.addEventListener("change",()=>{a=$.value===""?null:Number($.value),p()});for(const t of c.querySelectorAll("input[name=control]"))t.addEventListener("change",()=>{t.checked&&(o=t.value==="uniform"?"uniform":"stratified",K(G,{control:o}),p())});w.addEventListener("click",()=>{f==="playing"?n.pause():(f==="done"&&n.jump(0),n.play())}),A.addEventListener("click",()=>n.reset()),c.querySelector("#go-inspect").addEventListener("click",()=>{c.querySelector("#inspector").scrollIntoView({behavior:_.matches?"auto":"smooth",block:"start"}),y.focus({preventScroll:!0})}),c.querySelector("#export").addEventListener("click",()=>{const t=[r,...a===null?[]:[a]].map(l=>s.find(k=>k.block===l)),d={kind:"craig block record",fraction:"0.1",control:o,validation:e.validation,blocks:t.map(l=>({block:l.block,n:l.n,source:l.source,source_sha256:l.source_sha256,...l[o]}))};H(`study-028-block-${t.map(l=>l.block).join("-vs-")}-${o}.json`,d,e,V[o])}),p()}async function F(){C.setAttribute("aria-busy","true"),C.textContent="Loading saved results",P.hidden=!0;try{const e=await z();Y(e),c.setAttribute("data-ready",""),C.setAttribute("aria-busy","false"),C.textContent="Loaded"}catch{c.hidden=!0,C.setAttribute("aria-busy","false"),C.textContent="",P.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{F()});F();
