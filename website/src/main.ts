import "./base.css";
import "./style.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

type PriorKey = "proxy" | "noproxy";
interface Run { run: string; rmse: string; receipt_sha256: string }
interface Pair { pair: number; z1: Run; both: Run; gap: string }
interface Prior { mean: string; ci95: [string, string]; positive: string; pairs: Pair[]; claim_ids: string[] }
interface Study extends StudyData {
  label: string;
  paper: { gap: string; z1: string; both: string };
  priors: Record<PriorKey, Prior>;
  contrast: { mean: string; ci95: [string, string] };
  rerun: { cells: { run: string; first: string; rerun: string }[]; matched: boolean; scope: string };
  analysis_sha256: string;
}

const PREFS_KEY = "proxycheck-prefs";
const PRIOR_NAME: Record<PriorKey, string> = { proxy: "Paper's prior", noproxy: "U to Z2 link removed" };
const other = (p: PriorKey): PriorKey => (p === "proxy" ? "noproxy" : "proxy");

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
const claim = (d: Study, id: string) => d.claims.find((c) => c.id === id)!;
const dv = (d: Study, id: string, i: number) => claim(d, id).display_values[i];

// The causal diagram of the paper's Figure 2a: U -> Z2, U -> Y, Z1 -> Z2, Z1 -> T, T -> Y.
function diagram(prior: PriorKey, title: string): string {
  const node = (x: number, y: number, label: string, cls = "") =>
    `<g class="node ${cls}"><circle cx="${x}" cy="${y}" r="22"/><text x="${x}" y="${y + 6}" text-anchor="middle">${label}</text></g>`;
  const cut = prior === "noproxy"
    ? `<g class="cut"><line x1="207" y1="38" x2="223" y2="62"/><line x1="223" y1="38" x2="207" y2="62"/></g>` : "";
  return `<svg class="dag" viewBox="0 0 320 210" role="img" aria-label="${esc(title)}">
    <defs><marker id="ah-${prior}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" class="ah"/></marker>
    <marker id="ahr-${prior}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" class="ahr"/></marker></defs>
    <line class="edge" x1="74" y1="50" x2="134" y2="50" marker-end="url(#ah-${prior})"/>
    <line class="edge proxy-edge ${prior}" x1="246" y1="50" x2="186" y2="50" marker-end="url(#ahr-${prior})"/>
    <line class="edge" x1="50" y1="74" x2="50" y2="134" marker-end="url(#ah-${prior})"/>
    <line class="edge" x1="74" y1="160" x2="244" y2="160" marker-end="url(#ah-${prior})"/>
    <line class="edge" x1="270" y1="74" x2="270" y2="134" marker-end="url(#ah-${prior})"/>
    ${cut}
    <circle class="ring" cx="50" cy="50" r="29"/>
    <circle class="ring added" cx="160" cy="50" r="29"/>
    ${node(50, 50, "Z1")}${node(160, 50, "Z2")}${node(270, 50, "U", "latent")}${node(50, 160, "T")}${node(270, 160, "Y")}
  </svg>`;
}

function caseCard(d: Study, prior: PriorKey, pair: Pair, heading: string, id = ""): string {
  const edge = prior === "proxy" ? "U to Z2 edge drawn: Z2 carries information about U" : "U to Z2 edge struck out: Z2 depends on Z1 only";
  return `<figure class="case" ${id ? `id="${id}"` : ""}>
    <figcaption><span class="case-title">${esc(heading)}</span><span class="muted">${edge}</span></figcaption>
    ${diagram(prior, `Causal diagram, ${PRIOR_NAME[prior]}. ${edge}. Z1 ringed solid, Z2 ringed dashed as the covariate added in the second set.`)}
    <dl class="pair-list figures">
      <dt>RMSE with {Z1}</dt><dd class="num">${pair.z1.rmse}</dd>
      <dt>RMSE with {Z1, Z2}</dt><dd class="num">${pair.both.rmse}</dd>
      <dt>Gap, {Z1} minus {Z1, Z2}</dt><dd class="num gap">${pair.gap}</dd>
    </dl>
  </figure>`;
}

function chart(d: Study, sel: { prior: PriorKey; pair: number }): string {
  const lo = -0.07, hi = 0.09, W = 640, L = 150, R = 24;
  const x = (v: number) => L + ((v - lo) / (hi - lo)) * (W - L - R);
  const rows = (["proxy", "noproxy"] as PriorKey[]).map((p, i) => {
    const y = 56 + i * 76, pr = d.priors[p];
    const [a, b] = pr.ci95.map(Number);
    const dots = pr.pairs.map((q) => {
      const on = p === sel.prior && q.pair === sel.pair;
      return `<circle class="dot${on ? " on" : ""}" cx="${x(Number(q.gap)).toFixed(1)}" cy="${y + (q.pair - 2.5) * 6}" r="${on ? 6 : 4.5}"><title>Pair ${q.pair}: ${q.gap}</title></circle>`;
    }).join("");
    return `<g><text class="rowlab" x="0" y="${y + 4}">${PRIOR_NAME[p]}</text>
      <line class="ci" x1="${x(a)}" y1="${y}" x2="${x(b)}" y2="${y}"/>
      <line class="ci-end" x1="${x(a)}" y1="${y - 8}" x2="${x(a)}" y2="${y + 8}"/><line class="ci-end" x1="${x(b)}" y1="${y - 8}" x2="${x(b)}" y2="${y + 8}"/>
      <text class="cilab" x="${x(a)}" y="${y + 28}" text-anchor="middle">${pr.ci95[0]}</text><text class="cilab" x="${x(b)}" y="${y + 28}" text-anchor="middle">${pr.ci95[1]}</text>
      <line class="mean" x1="${x(Number(pr.mean))}" y1="${y - 14}" x2="${x(Number(pr.mean))}" y2="${y + 14}"/>
      ${dots}</g>`;
  }).join("");
  return `<svg class="chart" viewBox="0 0 ${W} 210" role="img" aria-labelledby="chart-title">
    <title id="chart-title">Per-pair gap in RMSE for both priors, with each prior's mean and 95% interval; the table below lists the same numbers</title>
    <line class="zero" x1="${x(0)}" y1="22" x2="${x(0)}" y2="190"/><text class="axlab" x="${x(0)}" y="16" text-anchor="middle">0</text>
    <line class="paper" x1="${x(Number(d.paper.gap))}" y1="30" x2="${x(Number(d.paper.gap))}" y2="190"/><text class="axlab paperlab" x="${x(Number(d.paper.gap)) + 6}" y="204">paper ${d.paper.gap}</text>
    ${rows}
  </svg>`;
}

function chartTable(d: Study): string {
  const body = (["proxy", "noproxy"] as PriorKey[]).map((p) => {
    const pr = d.priors[p];
    return `<tr><th scope="row">${PRIOR_NAME[p]}</th>${pr.pairs.map((q) => `<td class="num">${q.gap}</td>`).join("")}<td class="num">${pr.mean}</td><td class="num">${pr.ci95[0]} to ${pr.ci95[1]}</td></tr>`;
  }).join("");
  return `<div class="scroll-region" role="region" aria-label="Gap table" tabindex="0"><table>
    <caption>Gap per replicate pair, RMSE({Z1}) minus RMSE({Z1, Z2}), 1000 test tasks per run</caption>
    <thead><tr><th scope="col">Prior</th><th scope="col">Pair 1</th><th scope="col">Pair 2</th><th scope="col">Pair 3</th><th scope="col">Pair 4</th><th scope="col">Mean</th><th scope="col">95% interval</th></tr></thead>
    <tbody>${body}</tbody></table></div>`;
}

function render(raw: StudyData): void {
  const d = raw as Study;
  const P = d.priors.proxy, N = d.priors.noproxy;
  const saved = P.pairs[0];
  app.innerHTML = `
  <section class="lead" aria-labelledby="q">
    <div class="lead-text">
      <h1 id="q">Does Z2 lower the error because it stands in for the hidden U?</h1>
      <p>In the paper's adjustment set experiment with its Bernoulli prior, an amortized effect estimator reached RMSE ${d.paper.z1} when given {Z1} and ${d.paper.both} when given {Z1, Z2}, a gap of ${d.paper.gap} (Table 1). In the causal diagram Z2 is a child of the unobserved U, which is also a parent of the outcome Y.</p>
      <p class="finding"><span class="tag">Our answer: inconclusive</span> Across ${dv(d, "C1", 0)} of ${dv(d, "C1", 0)} runs (${dv(d, "C1", 1)} replicates of ${dv(d, "C1", 1)} cells), the gap under the paper's prior averaged ${P.mean}, 95% interval ${P.ci95[0]} to ${P.ci95[1]}, with ${P.positive} of 4 pairs positive.</p>
      <p>Control with the U to Z2 link removed: ${N.mean}, interval ${N.ci95[0]} to ${N.ci95[1]}, ${N.positive} of 4 positive. The difference between the two gaps was ${d.contrast.mean} (${d.contrast.ci95[0]} to ${d.contrast.ci95[1]}), so the run neither supports nor rules out the proxy explanation.</p>
      <p><a class="action" href="#bench">Open the pair bench</a></p>
    </div>
    ${caseCard(d, "proxy", saved, `Saved case: pair 1 under the paper's prior`)}
  </section>

  <section class="halves stack-grid" aria-label="The paper and our study">
    <article>
      <h2>The paper: Bernoulli prior, 500 epochs, online data</h2>
      <p><strong>What it set out to do.</strong> Propose a computational notion of identifiability: among adjustment sets that are all valid in theory, prefer the one that a learned estimator actually estimates best under a given prior over causal models. Table 1 applies this to the causal diagram drawn above, where the empty set, {Z1} and {Z1, Z2} are all valid.</p>
      <p><strong>Method in plain terms.</strong> A quantile conditional neural process (Q-CNP) is trained on many simulated tasks drawn from the prior, one model per adjustment set, to read a dataset and output the average treatment effect of T on Y. The set whose model has the lowest test RMSE is the preferred set for that prior.</p>
      <p><strong>Its result.</strong> {Z1, Z2} beat {Z1}: ${d.paper.both} against ${d.paper.z1}, a gap of ${d.paper.gap}, one number per cell with no spread reported.</p>
    </article>
    <article>
      <h2>Our runs: same prior and code, 100 epochs, offline data</h2>
      <p><strong>Reproduction, 20-epoch slice.</strong> ${esc(claim(d, "C11").text)} It could not check Table 1.</p>
      <p><strong>Extension at 100 epochs.</strong> We added a control prior identical to the paper's except that Z2 no longer depends on U. If Z2 helps only as a proxy, the gap should vanish there. ${esc(claim(d, "C5").text)}</p>
      <p><strong>How close we came.</strong> ${esc(claim(d, "C10").text)} The sign of our mean gap under the paper's prior agrees with the paper; at this precision that agreement is not evidence for the paper.</p>
    </article>
  </section>

  <section id="bench" class="bench" aria-labelledby="bench-h" tabindex="-1">
    <h2 id="bench-h">Pair bench: 4 replicate pairs per prior at 100 epochs</h2>
    <p class="muted">Each pair is one {Z1} run and one {Z1, Z2} run under the same prior, matched by replicate index. Runs are unseeded, so the two runs in a pair saw different tasks.</p>
    <div class="controls">
      <fieldset><legend>Prior</legend>
        <div class="chips">${(["proxy", "noproxy"] as PriorKey[]).map((p) => `<button type="button" class="chip" data-prior="${p}" aria-pressed="false">${PRIOR_NAME[p]}</button>`).join("")}</div>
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
    ${chartTable(d)}
  </section>

  <section class="more" aria-label="Details">
    <details><summary>Extension: the no-proxy prior</summary>
      <p>The paper's prior draws p(Z2 | U, Z1) for all four combinations of U and Z1. Ours sets p(Z2 | U = 1, Z1 = z) equal to p(Z2 | U = 0, Z1 = z), so Z2 depends on Z1 only and is independent of Y given T and Z1. Everything else, including the code path, is the same.</p>
      <p>${esc(claim(d, "C2").text)} ${esc(claim(d, "C3").text)} ${esc(claim(d, "C4").text)}</p></details>
    <details><summary>Reproduction of Table 1</summary>
      <p>${esc(claim(d, "C7").text)} ${esc(claim(d, "C11").text)} ${esc(claim(d, "C6").text)}</p></details>
    <details><summary>Methods and limits</summary>
      <p>${esc(claim(d, "C10").text)} Only the Bernoulli prior and the {Z1} and {Z1, Z2} sets were tested; the RandomMLP prior, the empty set and the Q-TNP backbone were not. Runs were CPU only on a shared machine.</p>
      <p>${esc(claim(d, "C12").text)}</p></details>
    <details><summary>Evidence and checks</summary>
      <p>${esc(claim(d, "C8").text)} ${esc(claim(d, "C9").text)}</p>
      <ul class="claims">${d.claims.map((c) => `<li><span class="num">${c.id}</span> ${esc(c.text)}</li>`).join("")}</ul>
      <p class="muted small">Data file sha256 <span class="hash">${d.data_sha256}</span>; validated analysis sha256 <span class="hash">${d.analysis_sha256}</span>.</p></details>
    <details><summary>Sources and licenses</summary>
      <ul>
        <li>Computational Identifiability (Bynum, Ranganath and Cho), <a href="https://arxiv.org/abs/2606.19361">arXiv 2606.19361v1</a>; Table 1 and Figure 2a.</li>
        <li>metadentify code, <a href="https://github.com/lbynum/metadentify">github.com/lbynum/metadentify</a>, MIT license; the training pipeline used for every run.</li>
        <li>Design audit after Unslop by Damir Sokolovsky, CC BY 4.0.</li>
      </ul>
      <p class="muted small">This page shows numbers and identifiers only; it shows no model-generated or scraped text, so nothing needed redaction.</p></details>
  </section>`;

  const prefs = readPrefs(PREFS_KEY, { prior: "proxy" as PriorKey, pair: 1, compare: false });
  if (!(prefs.prior in d.priors)) prefs.prior = "proxy";
  if (![1, 2, 3, 4].includes(prefs.pair)) prefs.pair = 1;
  prefs.compare = prefs.compare === true;
  const sel = { prior: prefs.prior as PriorKey, pair: prefs.pair, compare: prefs.compare };

  const pairsBox = app.querySelector<HTMLElement>("#pairs")!;
  const cards = app.querySelector<HTMLElement>("#cards")!;
  const evidence = app.querySelector<HTMLElement>("#evidence")!;
  const chartBox = app.querySelector<HTMLElement>("#chart")!;
  const compare = app.querySelector<HTMLInputElement>("#compare")!;
  const play = app.querySelector<HTMLButtonElement>("#play")!;
  const playstate = app.querySelector<HTMLElement>("#playstate")!;

  function update(): void {
    const pr = d.priors[sel.prior];
    const pair = pr.pairs[sel.pair - 1];
    app.querySelectorAll<HTMLButtonElement>("[data-prior]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.prior === sel.prior)));
    pairsBox.innerHTML = pr.pairs.map((q) => `<button type="button" class="chip" data-pair="${q.pair}" aria-pressed="${q.pair === sel.pair}">Pair ${q.pair} <span class="num">${q.gap}</span></button>`).join("");
    compare.checked = sel.compare;
    const o = other(sel.prior);
    cards.innerHTML = caseCard(d, sel.prior, pair, `Pair ${sel.pair}, ${PRIOR_NAME[sel.prior]}`, "case-main")
      + (sel.compare ? caseCard(d, o, d.priors[o].pairs[sel.pair - 1], `Pair ${sel.pair}, ${PRIOR_NAME[o]}`, "case-compare") : "");
    evidence.innerHTML = `
      <dt>Runs</dt><dd class="num">${pair.z1.run}, ${pair.both.run}</dd>
      <dt>RMSE with {Z1}</dt><dd class="num">${pair.z1.rmse}</dd>
      <dt>RMSE with {Z1, Z2}</dt><dd class="num">${pair.both.rmse}</dd>
      <dt>Gap</dt><dd class="num" id="ev-gap">${pair.gap}</dd>
      <dt>Direction</dt><dd id="ev-dir">${Number(pair.gap) > 0 ? "{Z1, Z2} lower, as in the paper" : "{Z1} lower, opposite to the paper"}</dd>
      <dt>Prior's mean gap</dt><dd class="num">${pr.mean} (${pr.ci95[0]} to ${pr.ci95[1]})</dd>
      <dt>Receipt sha256, {Z1}</dt><dd class="hash">${pair.z1.receipt_sha256}</dd>
      <dt>Receipt sha256, {Z1, Z2}</dt><dd class="hash">${pair.both.receipt_sha256}</dd>`;
    chartBox.innerHTML = chart(d, sel);
    writePrefs(PREFS_KEY, sel);
  }

  app.querySelectorAll<HTMLButtonElement>("[data-prior]").forEach((b) => b.addEventListener("click", () => { sel.prior = b.dataset.prior as PriorKey; update(); }));
  pairsBox.addEventListener("click", (e) => {
    const b = (e.target as HTMLElement).closest<HTMLButtonElement>("[data-pair]");
    if (b) { sel.pair = Number(b.dataset.pair); update(); }
  });
  compare.addEventListener("change", () => { sel.compare = compare.checked; update(); });

  const playback = new Playback(4, 900, (i) => { sel.pair = i + 1; update(); }, (s) => {
    playstate.textContent = s;
    play.textContent = s === "playing" ? "Pause" : "Step through pairs";
  });
  if (reducedMotion.matches) play.hidden = true;
  play.addEventListener("click", () => {
    if (play.textContent === "Pause") { playback.pause(); return; }
    if (sel.pair === 4) playback.jump(0);
    else playback.jump(sel.pair - 1);
    playback.play();
  });

  app.querySelector("#export")!.addEventListener("click", () => {
    const pick = (p: PriorKey) => ({ prior: p, pair: d.priors[p].pairs[sel.pair - 1] });
    const payload = { kind: "pair-note", selected: pick(sel.prior), compared_with: sel.compare ? pick(other(sel.prior)) : null };
    downloadJson(`proxy-check-pair-${sel.prior}-${sel.pair}.json`, payload, d, d.priors[sel.prior].claim_ids);
  });
  update();
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
