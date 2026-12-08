(function(){const e=document.createElement("link").relList;if(e&&e.supports&&e.supports("modulepreload"))return;for(const s of document.querySelectorAll('link[rel="modulepreload"]'))n(s);new MutationObserver(s=>{for(const i of s)if(i.type==="childList")for(const a of i.addedNodes)a.tagName==="LINK"&&a.rel==="modulepreload"&&n(a)}).observe(document,{childList:!0,subtree:!0});function r(s){const i={};return s.integrity&&(i.integrity=s.integrity),s.referrerPolicy&&(i.referrerPolicy=s.referrerPolicy),s.crossOrigin==="use-credentials"?i.credentials="include":s.crossOrigin==="anonymous"?i.credentials="omit":i.credentials="same-origin",i}function n(s){if(s.ep)return;s.ep=!0;const i=r(s);fetch(s.href,i)}})();async function T(){const t=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!t.ok)throw new Error(`HTTP ${t.status}`);const e=await t.json();if(e.schema!==1||!Array.isArray(e.claims))throw new Error("unexpected data shape");return e}function j(t,e){try{const r=localStorage.getItem(t);if(!r)return e;const n=JSON.parse(r);return typeof n=="object"&&n!==null?{...e,...n}:e}catch{return e}}function U(t,e){try{localStorage.setItem(t,JSON.stringify(e))}catch{}}function N(t,e,r,n){const s={schema:1,package_version:r.package_version,data_sha256:r.data_sha256,claim_ids:n,exported_at:new Date().toISOString(),...e},i=new Blob([JSON.stringify(s,null,1)],{type:"application/json"}),a=document.createElement("a");a.href=URL.createObjectURL(i),a.download=t,a.click(),URL.revokeObjectURL(a.href)}const M=window.matchMedia("(prefers-reduced-motion: reduce)");class O{constructor(e,r,n,s){this.steps=e,this.intervalMs=r,this.onStep=n,this.onState=s,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(M.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(e){this.step=Math.max(0,Math.min(e,this.steps-1)),this.onStep(this.step)}stop(e){window.clearInterval(this.timer),this.timer=void 0,this.onState(e)}}const P="proxycheck-prefs",w={proxy:"Paper's prior",noproxy:"U to Z2 link removed"},E=t=>t==="proxy"?"noproxy":"proxy",$=document.querySelector("#status"),L=document.querySelector("#error"),u=document.querySelector("#app"),l=t=>t.replace(/[&<>"]/g,e=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[e]),h=(t,e)=>t.claims.find(r=>r.id===e),Z=(t,e,r)=>h(t,e).display_values[r];function I(t,e){const r=(s,i,a,c="")=>`<g class="node ${c}"><circle cx="${s}" cy="${i}" r="22"/><text x="${s}" y="${i+6}" text-anchor="middle">${a}</text></g>`,n=t==="noproxy"?'<g class="cut"><line x1="207" y1="38" x2="223" y2="62"/><line x1="223" y1="38" x2="207" y2="62"/></g>':"";return`<svg class="dag" viewBox="0 0 320 210" role="img" aria-label="${l(e)}">
    <defs><marker id="ah-${t}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" class="ah"/></marker>
    <marker id="ahr-${t}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" class="ahr"/></marker></defs>
    <line class="edge" x1="74" y1="50" x2="134" y2="50" marker-end="url(#ah-${t})"/>
    <line class="edge proxy-edge ${t}" x1="246" y1="50" x2="186" y2="50" marker-end="url(#ahr-${t})"/>
    <line class="edge" x1="50" y1="74" x2="50" y2="134" marker-end="url(#ah-${t})"/>
    <line class="edge" x1="74" y1="160" x2="244" y2="160" marker-end="url(#ah-${t})"/>
    <line class="edge" x1="270" y1="74" x2="270" y2="134" marker-end="url(#ah-${t})"/>
    ${n}
    <circle class="ring" cx="50" cy="50" r="29"/>
    <circle class="ring added" cx="160" cy="50" r="29"/>
    ${r(50,50,"Z1")}${r(160,50,"Z2")}${r(270,50,"U","latent")}${r(50,160,"T")}${r(270,160,"Y")}
  </svg>`}function C(t,e,r,n,s=""){const i=e==="proxy"?"U to Z2 edge drawn: Z2 carries information about U":"U to Z2 edge struck out: Z2 depends on Z1 only";return`<figure class="case" ${s?`id="${s}"`:""}>
    <figcaption><span class="case-title">${l(n)}</span><span class="muted">${i}</span></figcaption>
    ${I(e,`Causal diagram, ${w[e]}. ${i}. Z1 ringed solid, Z2 ringed dashed as the covariate added in the second set.`)}
    <dl class="pair-list figures">
      <dt>RMSE with {Z1}</dt><dd class="num">${r.z1.rmse}</dd>
      <dt>RMSE with {Z1, Z2}</dt><dd class="num">${r.both.rmse}</dd>
      <dt>Gap, {Z1} minus {Z1, Z2}</dt><dd class="num gap">${r.gap}</dd>
    </dl>
  </figure>`}function _(t,e){const c=g=>150+(g- -.07)/.16*466,S=["proxy","noproxy"].map((g,k)=>{const d=56+k*76,m=t.priors[g],[x,y]=m.ci95.map(Number),b=m.pairs.map(o=>{const p=g===e.prior&&o.pair===e.pair;return`<circle class="dot${p?" on":""}" cx="${c(Number(o.gap)).toFixed(1)}" cy="${d+(o.pair-2.5)*6}" r="${p?6:4.5}"><title>Pair ${o.pair}: ${o.gap}</title></circle>`}).join("");return`<g><text class="rowlab" x="0" y="${d+4}">${w[g]}</text>
      <line class="ci" x1="${c(x)}" y1="${d}" x2="${c(y)}" y2="${d}"/>
      <line class="ci-end" x1="${c(x)}" y1="${d-8}" x2="${c(x)}" y2="${d+8}"/><line class="ci-end" x1="${c(y)}" y1="${d-8}" x2="${c(y)}" y2="${d+8}"/>
      <text class="cilab" x="${c(x)}" y="${d+28}" text-anchor="middle">${m.ci95[0]}</text><text class="cilab" x="${c(y)}" y="${d+28}" text-anchor="middle">${m.ci95[1]}</text>
      <line class="mean" x1="${c(Number(m.mean))}" y1="${d-14}" x2="${c(Number(m.mean))}" y2="${d+14}"/>
      ${b}</g>`}).join("");return`<svg class="chart" viewBox="0 0 640 210" role="img" aria-labelledby="chart-title">
    <title id="chart-title">Per-pair gap in RMSE for both priors, with each prior's mean and 95% interval; the table below lists the same numbers</title>
    <line class="zero" x1="${c(0)}" y1="22" x2="${c(0)}" y2="190"/><text class="axlab" x="${c(0)}" y="16" text-anchor="middle">0</text>
    <line class="paper" x1="${c(Number(t.paper.gap))}" y1="30" x2="${c(Number(t.paper.gap))}" y2="190"/><text class="axlab paperlab" x="${c(Number(t.paper.gap))+6}" y="204">paper ${t.paper.gap}</text>
    ${S}
  </svg>`}function q(t){return`<div class="scroll-region" role="region" aria-label="Gap table" tabindex="0"><table>
    <caption>Gap per replicate pair, RMSE({Z1}) minus RMSE({Z1, Z2}), 1000 test tasks per run</caption>
    <thead><tr><th scope="col">Prior</th><th scope="col">Pair 1</th><th scope="col">Pair 2</th><th scope="col">Pair 3</th><th scope="col">Pair 4</th><th scope="col">Mean</th><th scope="col">95% interval</th></tr></thead>
    <tbody>${["proxy","noproxy"].map(r=>{const n=t.priors[r];return`<tr><th scope="row">${w[r]}</th>${n.pairs.map(s=>`<td class="num">${s.gap}</td>`).join("")}<td class="num">${n.mean}</td><td class="num">${n.ci95[0]} to ${n.ci95[1]}</td></tr>`}).join("")}</tbody></table></div>`}function A(t){const e=t,r=e.priors.proxy,n=e.priors.noproxy,s=r.pairs[0];u.innerHTML=`
  <section class="lead" aria-labelledby="q">
    <div class="lead-text">
      <h1 id="q">Does Z2 lower the error because it stands in for the hidden U?</h1>
      <p>In the paper's adjustment set experiment with its Bernoulli prior, an amortized effect estimator reached RMSE ${e.paper.z1} when given {Z1} and ${e.paper.both} when given {Z1, Z2}, a gap of ${e.paper.gap} (Table 1). In the causal diagram Z2 is a child of the unobserved U, which is also a parent of the outcome Y.</p>
      <p class="finding"><span class="tag">Our answer: inconclusive</span> Across ${Z(e,"C1",0)} of ${Z(e,"C1",0)} runs (${Z(e,"C1",1)} replicates of ${Z(e,"C1",1)} cells), the gap under the paper's prior averaged ${r.mean}, 95% interval ${r.ci95[0]} to ${r.ci95[1]}, with ${r.positive} of 4 pairs positive.</p>
      <p>Control with the U to Z2 link removed: ${n.mean}, interval ${n.ci95[0]} to ${n.ci95[1]}, ${n.positive} of 4 positive. The difference between the two gaps was ${e.contrast.mean} (${e.contrast.ci95[0]} to ${e.contrast.ci95[1]}), so the run neither supports nor rules out the proxy explanation.</p>
      <p><a class="action" href="#bench">Open the pair bench</a></p>
    </div>
    ${C(e,"proxy",s,"Saved case: pair 1 under the paper's prior")}
  </section>

  <section class="halves stack-grid" aria-label="The paper and our study">
    <article>
      <h2>The paper: Bernoulli prior, 500 epochs, online data</h2>
      <p><strong>What it set out to do.</strong> Propose a computational notion of identifiability: among adjustment sets that are all valid in theory, prefer the one that a learned estimator actually estimates best under a given prior over causal models. Table 1 applies this to the causal diagram drawn above, where the empty set, {Z1} and {Z1, Z2} are all valid.</p>
      <p><strong>Method in plain terms.</strong> A quantile conditional neural process (Q-CNP) is trained on many simulated tasks drawn from the prior, one model per adjustment set, to read a dataset and output the average treatment effect of T on Y. The set whose model has the lowest test RMSE is the preferred set for that prior.</p>
      <p><strong>Its result.</strong> {Z1, Z2} beat {Z1}: ${e.paper.both} against ${e.paper.z1}, a gap of ${e.paper.gap}, one number per cell with no spread reported.</p>
    </article>
    <article>
      <h2>Our runs: same prior and code, 100 epochs, offline data</h2>
      <p><strong>Reproduction, 20-epoch slice.</strong> ${l(h(e,"C11").text)} It could not check Table 1.</p>
      <p><strong>Extension at 100 epochs.</strong> We added a control prior identical to the paper's except that Z2 no longer depends on U. If Z2 helps only as a proxy, the gap should vanish there. ${l(h(e,"C5").text)}</p>
      <p><strong>How close we came.</strong> ${l(h(e,"C10").text)} The sign of our mean gap under the paper's prior agrees with the paper; at this precision that agreement is not evidence for the paper.</p>
    </article>
  </section>

  <section id="bench" class="bench" aria-labelledby="bench-h" tabindex="-1">
    <h2 id="bench-h">Pair bench: 4 replicate pairs per prior at 100 epochs</h2>
    <p class="muted">Each pair is one {Z1} run and one {Z1, Z2} run under the same prior, matched by replicate index. Runs are unseeded, so the two runs in a pair saw different tasks.</p>
    <div class="controls">
      <fieldset><legend>Prior</legend>
        <div class="chips">${["proxy","noproxy"].map(o=>`<button type="button" class="chip" data-prior="${o}" aria-pressed="false">${w[o]}</button>`).join("")}</div>
      </fieldset>
      <fieldset><legend>Pair</legend>
        <div class="chips" id="pairs"></div>
      </fieldset>
      <label class="check"><input type="checkbox" id="compare"> Compare with the same pair under the other prior</label>
    </div>
    <div class="bench-body">
      <div class="cards" id="cards"></div>
      <div class="sheet">
        <h3>Evidence for this pair</h3>
        <dl class="pair-list" id="evidence"></dl>
        <div class="row-actions">
          <button type="button" id="play">Step through pairs</button>
          <span id="playstate" class="muted" aria-live="polite">paused</span>
          <button type="button" id="export">Export pair note</button>
        </div>
        <p class="muted small">The note carries the data file's sha256 and the claim ids, and the package's checker accepts it.</p>
      </div>
    </div>
    <h3>Gap per pair, both priors</h3>
    <div class="scroll-region" role="region" aria-label="Gap chart" tabindex="0" id="chart"></div>
    ${q(e)}
  </section>

  <section class="more" aria-label="Details">
    <details><summary>Extension: the no-proxy prior</summary>
      <p>The paper's prior draws p(Z2 | U, Z1) for all four combinations of U and Z1. Ours sets p(Z2 | U = 1, Z1 = z) equal to p(Z2 | U = 0, Z1 = z), so Z2 depends on Z1 only and is independent of Y given T and Z1. Everything else, including the code path, is the same.</p>
      <p>${l(h(e,"C2").text)} ${l(h(e,"C3").text)} ${l(h(e,"C4").text)}</p></details>
    <details><summary>Reproduction of Table 1</summary>
      <p>${l(h(e,"C7").text)} ${l(h(e,"C11").text)} ${l(h(e,"C6").text)}</p></details>
    <details><summary>Methods and limits</summary>
      <p>${l(h(e,"C10").text)} Only the Bernoulli prior and the {Z1} and {Z1, Z2} sets were tested; the RandomMLP prior, the empty set and the Q-TNP backbone were not. Runs were CPU only on a shared machine.</p>
      <p>${l(h(e,"C12").text)}</p></details>
    <details><summary>Evidence and checks</summary>
      <p>${l(h(e,"C8").text)} ${l(h(e,"C9").text)}</p>
      <ul class="claims">${e.claims.map(o=>`<li><span class="num">${o.id}</span> ${l(o.text)}</li>`).join("")}</ul>
      <p class="muted small">Data file sha256 <span class="hash">${e.data_sha256}</span>; validated analysis sha256 <span class="hash">${e.analysis_sha256}</span>.</p></details>
    <details><summary>Sources and licenses</summary>
      <ul>
        <li>Computational Identifiability (Bynum, Ranganath and Cho), <a href="https://arxiv.org/abs/2606.19361">arXiv 2606.19361v1</a>; Table 1 and Figure 2a.</li>
        <li>metadentify code, <a href="https://github.com/lbynum/metadentify">github.com/lbynum/metadentify</a>, MIT license; the training pipeline used for every run.</li>
        <li>Design audit after Unslop by Damir Sokolovsky, CC BY 4.0.</li>
      </ul>
      <p class="muted small">This page shows numbers and identifiers only; it shows no model-generated or scraped text, so nothing needed redaction.</p></details>
  </section>`;const i=j(P,{prior:"proxy",pair:1,compare:!1});i.prior in e.priors||(i.prior="proxy"),[1,2,3,4].includes(i.pair)||(i.pair=1),i.compare=i.compare===!0;const a={prior:i.prior,pair:i.pair,compare:i.compare},c=u.querySelector("#pairs"),S=u.querySelector("#cards"),g=u.querySelector("#evidence"),k=u.querySelector("#chart"),d=u.querySelector("#compare"),m=u.querySelector("#play"),x=u.querySelector("#playstate");function y(){const o=e.priors[a.prior],p=o.pairs[a.pair-1];u.querySelectorAll("[data-prior]").forEach(f=>f.setAttribute("aria-pressed",String(f.dataset.prior===a.prior))),c.innerHTML=o.pairs.map(f=>`<button type="button" class="chip" data-pair="${f.pair}" aria-pressed="${f.pair===a.pair}">Pair ${f.pair} <span class="num">${f.gap}</span></button>`).join(""),d.checked=a.compare;const v=E(a.prior);S.innerHTML=C(e,a.prior,p,`Pair ${a.pair}, ${w[a.prior]}`,"case-main")+(a.compare?C(e,v,e.priors[v].pairs[a.pair-1],`Pair ${a.pair}, ${w[v]}`,"case-compare"):""),g.innerHTML=`
      <dt>Runs</dt><dd class="num">${p.z1.run}, ${p.both.run}</dd>
      <dt>RMSE with {Z1}</dt><dd class="num">${p.z1.rmse}</dd>
      <dt>RMSE with {Z1, Z2}</dt><dd class="num">${p.both.rmse}</dd>
      <dt>Gap</dt><dd class="num" id="ev-gap">${p.gap}</dd>
      <dt>Direction</dt><dd id="ev-dir">${Number(p.gap)>0?"{Z1, Z2} lower, as in the paper":"{Z1} lower, opposite to the paper"}</dd>
      <dt>Prior's mean gap</dt><dd class="num">${o.mean} (${o.ci95[0]} to ${o.ci95[1]})</dd>
      <dt>Receipt sha256, {Z1}</dt><dd class="hash">${p.z1.receipt_sha256}</dd>
      <dt>Receipt sha256, {Z1, Z2}</dt><dd class="hash">${p.both.receipt_sha256}</dd>`,k.innerHTML=_(e,a),U(P,a)}u.querySelectorAll("[data-prior]").forEach(o=>o.addEventListener("click",()=>{a.prior=o.dataset.prior,y()})),c.addEventListener("click",o=>{const p=o.target.closest("[data-pair]");p&&(a.pair=Number(p.dataset.pair),y())}),d.addEventListener("change",()=>{a.compare=d.checked,y()});const b=new O(4,900,o=>{a.pair=o+1,y()},o=>{x.textContent=o,m.textContent=o==="playing"?"Pause":"Step through pairs"});M.matches&&(m.hidden=!0),m.addEventListener("click",()=>{if(m.textContent==="Pause"){b.pause();return}a.pair===4?b.jump(0):b.jump(a.pair-1),b.play()}),u.querySelector("#export").addEventListener("click",()=>{const o=v=>({prior:v,pair:e.priors[v].pairs[a.pair-1]}),p={kind:"pair-note",selected:o(a.prior),compared_with:a.compare?o(E(a.prior)):null};N(`proxy-check-pair-${a.prior}-${a.pair}.json`,p,e,e.priors[a.prior].claim_ids)}),y()}async function R(){$.hidden=!1,$.setAttribute("aria-busy","true"),$.textContent="Loading saved results",L.hidden=!0;try{const t=await T();A(t),u.hidden=!1,u.setAttribute("data-ready",""),$.setAttribute("aria-busy","false"),$.textContent="Saved results loaded",$.hidden=!0}catch{$.setAttribute("aria-busy","false"),$.textContent="",L.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{R()});R();
