import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

type Arm = "stratified" | "uniform";
interface ArmValues { on_ratio: number; off_ratio: number; D: number; craig_err_on: number; random_err_on: number; craig_err_off: number; random_err_off: number }
interface Block { block: number; n: number; source: string; source_sha256: string; top_decile_share_on: number; top_decile_share_off: number; stratified: ArmValues; uniform: ArmValues }
interface Claim { id: string; text: string; label: string; display_values: string[] }
interface Site extends StudyData { blocks: Block[]; example_block: number; validation: string; claims: Claim[] }

const PREFS_KEY = "study-028-prefs";
const ARM_NAME: Record<Arm, string> = { stratified: "class-stratified random subsets", uniform: "uniform random subsets, as in the paper" };
const EXPORT_CLAIMS: Record<Arm, string[]> = { stratified: ["C1", "C2", "C5", "C9", "C12"], uniform: ["C6", "C9", "C12"] };

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string): string => s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]!);
const f3 = (x: number): string => x.toFixed(3);
const r1 = (x: number): number => Math.round(x * 10) / 10;

function claim(data: Site, id: string): Claim {
  const c = data.claims.find((k) => k.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return c;
}

function claimBlock(data: Site, id: string): string {
  const c = claim(data, id);
  return `<p class="claim" data-claim="${c.id}">${esc(c.text)} <span class="evidence">(${esc(c.label)})</span></p>`;
}

// Chart metrics follow the root font size (u) and the measured width (w), so labels stay readable at 200 and 250 percent text.
function chartSvg(blocks: Block[], arm: Arm, a: number, b: number | null, w: number, u: number): string {
  const fs = r1(0.8125 * u);
  const compact = w - 5.2 * fs < 14 * fs;
  const left = compact ? r1(2.2 * fs) : r1(5.2 * fs);
  const right = r1(1.2 * fs);
  const rowH = compact ? r1(1.35 * fs) : r1(2.4 * fs);
  const top = compact ? r1(1.6 * fs) : r1(0.6 * fs);
  const yEnd = top + blocks.length * rowH;
  const H = r1(yEnd + 2.2 * fs);
  const all = blocks.flatMap((k) => [k.stratified.on_ratio, k.stratified.off_ratio, k.uniform.on_ratio, k.uniform.off_ratio]);
  const lo = Math.log10(Math.min(...all) * 0.85);
  const hi = Math.log10(Math.max(1, ...all) * 1.12);
  const x = (v: number): number => r1(left + ((Math.log10(v) - lo) / (hi - lo)) * (w - left - right));
  const ticks: number[] = [];
  for (const t of [1, 0.5, 0.3, 0.2, 0.1]) {
    if (Math.log10(t) < lo || Math.log10(t) > hi) continue;
    if (ticks.length && x(ticks[ticks.length - 1]) - x(t) < 2.6 * fs) continue;
    ticks.push(t);
  }
  const rOn = r1(Math.max(4.5, 0.42 * fs)), rOff = r1(Math.max(4, 0.36 * fs)), sw = r1(Math.max(2, 0.14 * fs));
  const parts: string[] = [];
  blocks.forEach((k, i) => {
    const y0 = top + i * rowH;
    if (k.block === a) parts.push(`<rect class="band-a" x="0" y="${y0}" width="${w}" height="${rowH}" rx="4"/>`);
    else if (k.block === b) parts.push(`<rect class="band-b" x="0.5" y="${y0 + 0.5}" width="${w - 1}" height="${rowH - 1}" rx="4"/>`);
  });
  if (compact) parts.push(`<text class="row-label" x="0" y="${r1(top - 0.5 * fs)}">block</text>`);
  for (const t of ticks) {
    parts.push(`<line class="${t === 1 ? "rule-one" : "grid"}" x1="${x(t)}" x2="${x(t)}" y1="${top}" y2="${yEnd}"/>`);
    parts.push(`<text class="tick" x="${x(t)}" y="${r1(yEnd + 1.5 * fs)}" text-anchor="middle">${t}</text>`);
  }
  blocks.forEach((k, i) => {
    const y0 = top + i * rowH;
    const y = r1(y0 + rowH / 2);
    const v = k[arm];
    parts.push(`<text class="row-label" x="${r1(left - 0.6 * fs)}" y="${r1(y + 0.35 * fs)}" text-anchor="end">${compact ? k.block : `block ${k.block}`}</text>`);
    parts.push(`<line class="tether" x1="${x(v.on_ratio)}" x2="${x(v.off_ratio)}" y1="${y}" y2="${y}" stroke-width="${sw}"/>`);
    parts.push(`<circle class="on" cx="${x(v.on_ratio)}" cy="${y}" r="${rOn}"/>`);
    parts.push(`<circle class="off" cx="${x(v.off_ratio)}" cy="${y}" r="${rOff}" stroke-width="${sw}"/>`);
  });
  return `<svg viewBox="0 0 ${w} ${H}" width="${w}" height="${H}" font-size="${fs}" role="img" aria-labelledby="rail-title rail-desc"><title id="rail-title">Tether rail for every held-out block</title><desc id="rail-desc">For each block, a filled dot marks CRAIG's error ratio on the SGD path and an open ring marks the ratio at random points of the same norms, against ${esc(ARM_NAME[arm])}. In every block the ring sits left of the dot.</desc>${parts.join("")}</svg>`;
}

function mark(kind: "on" | "off"): string {
  return kind === "on"
    ? `<svg class="mark" viewBox="0 0 16 16" aria-hidden="true"><circle class="on" cx="8" cy="8" r="5.5"/></svg>`
    : `<svg class="mark" viewBox="0 0 16 16" aria-hidden="true"><circle class="off" cx="8" cy="8" r="5" stroke-width="2.25"/></svg>`;
}

function render(data: Site): void {
  if (!Array.isArray(data.blocks) || data.blocks.length === 0) throw new Error("no blocks");
  const blocks = data.blocks;
  const ids = blocks.map((k) => k.block);
  const prefs = readPrefs<{ control: string }>(PREFS_KEY, { control: "stratified" });
  let arm: Arm = prefs.control === "uniform" ? "uniform" : "stratified";
  let a = ids.includes(data.example_block) ? data.example_block : ids[0];
  let b: number | null = null;
  const ex = blocks.find((k) => k.block === data.example_block) ?? blocks[0];
  const options = ids.map((i) => `<option value="${i}">Block ${i}</option>`).join("");
  const c1 = claim(data, "C1");

  app.innerHTML = `
  <div class="wrap">
    <section class="hero" aria-labelledby="question">
      <div class="hero-text">
        <h1 id="question">CRAIG beyond the training path</h1>
        <p class="lede">Figure 2 of the CRAIG paper checks its weighted subset's gradient error only along one SGD path. We also checked random points of the same norms.</p>
        <p class="opening-action"><button id="go-inspect" class="btn btn-primary" type="button">Compare held-out blocks</button></p>
        <div class="finding">
          <h2 class="h-small">Off the path, class-stratified control, fraction 0.1</h2>
          <p class="figure-num">${esc(c1.display_values[0])} of ${esc(c1.display_values[1])} blocks</p>
          ${claimBlock(data, "C1")}
        </div>
        <div class="finding">
          <h2 class="h-small">On the SGD path, where Figure 2 measures, class-stratified control</h2>
          ${claimBlock(data, "C5")}
        </div>
        <div class="finding scope">
          <h2 class="h-small">Scope and not run</h2>
          ${claimBlock(data, "C12")}
          ${claimBlock(data, "C13")}
        </div>
        <div class="example panel">
          <h2 class="h-small">Saved example: block ${ex.block}, D nearest the mean, class-stratified control</h2>
          <dl class="pair-list">
            <dt>${mark("on")} On the path</dt><dd>${f3(ex.stratified.on_ratio)}</dd>
            <dt>${mark("off")} Random points</dt><dd>${f3(ex.stratified.off_ratio)}</dd>
            <dt>D</dt><dd>${f3(ex.stratified.D)}</dd>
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
          <p class="legend"><span>${mark("on")} on the SGD path</span> <span>${mark("off")} random points, same norms</span></p>
          <p>Fraction 0.1. Axis: CRAIG error over control error, log scale; 1 means no better than random.</p>
        </figcaption>
      </figure>
    </section>

    <section id="inspector" aria-labelledby="inspector-h">
      <h2 id="inspector-h">Block inspector, fraction 0.1</h2>
      <p>Pick a held-out block, compare a second, download the record.</p>
      <div class="controls">
        <div class="field"><label for="block-a">Block</label><select id="block-a">${options}</select></div>
        <div class="field"><label for="block-b">Compare with</label><select id="block-b"><option value="">No second block</option>${options}</select></div>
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
        ${claimBlock(data, "C5")}
        <h3>How close in size: development block, uniform control, fraction 0.1</h3>
        ${claimBlock(data, "C11")}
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
        ${claimBlock(data, "C2")}
        <h3>Off the path against on the path, class-stratified control, fraction 0.1</h3>
        ${claimBlock(data, "C3")}
        ${claimBlock(data, "C4")}
      </details>
      <details>
        <summary>Other settings</summary>
        <h3>The paper's uniform control, fraction 0.1</h3>
        ${claimBlock(data, "C6")}
        <h3>At 10 times the path norms, and at fraction 0.3, class-stratified control</h3>
        ${claimBlock(data, "C7")}
        <h3>Mechanism check on and off the path: where the gradient sits</h3>
        ${claimBlock(data, "C8")}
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
        ${claimBlock(data, "C9")}
        <h3>Clean rerun, same laptop and environment</h3>
        ${claimBlock(data, "C10")}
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
  </div>`;
  app.hidden = false;

  const selA = app.querySelector<HTMLSelectElement>("#block-a")!;
  const selB = app.querySelector<HTMLSelectElement>("#block-b")!;
  const chart = app.querySelector<HTMLElement>("#chart")!;
  const probe = app.querySelector<HTMLElement>("#chart-probe")!;
  const caption = app.querySelector<HTMLElement>("#chart-caption-control")!;
  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const resetBtn = app.querySelector<HTMLButtonElement>("#reset")!;
  const playState = app.querySelector<HTMLElement>("#playstate")!;
  let state: "stopped" | "playing" | "paused" | "done" = "stopped";
  let drawn = { w: 0, u: 0 };

  const rows: [string, (k: Block) => string][] = [
    ["Ratio on the SGD path (filled dot)", (k) => f3(k[arm].on_ratio)],
    ["Ratio at random points (open ring)", (k) => f3(k[arm].off_ratio)],
    ["D, log off minus log on", (k) => f3(k[arm].D)],
    ["Error on the path, CRAIG / random control", (k) => `${f3(k[arm].craig_err_on)} / ${f3(k[arm].random_err_on)}`],
    ["Error at random points, CRAIG / random control", (k) => `${f3(k[arm].craig_err_off)} / ${f3(k[arm].random_err_off)}`],
    ["Top 10 percent gradient share, on / off the path", (k) => `${f3(k.top_decile_share_on)} / ${f3(k.top_decile_share_off)}`],
    ["Source file and sha256 prefix", (k) => `<code>${esc(k.source)}</code> <code>${k.source_sha256.slice(0, 12)}</code>`],
  ];

  function drawChart(force: boolean): void {
    const w = Math.max(240, Math.round(probe.getBoundingClientRect().width)) || 640;
    const u = parseFloat(getComputedStyle(document.documentElement).fontSize) || 16;
    if (!force && w === drawn.w && u === drawn.u) return;
    drawn = { w, u };
    chart.innerHTML = chartSvg(blocks, arm, a, b, w, u);
  }

  function update(): void {
    const ka = blocks.find((k) => k.block === a)!;
    const kb = b === null ? null : blocks.find((k) => k.block === b) ?? null;
    drawChart(true);
    caption.textContent = `Control shown: ${ARM_NAME[arm]}.`;
    app.querySelector("#table-caption")!.textContent = `Block ${ka.block}${kb ? ` compared with block ${kb.block}` : ""}, against ${ARM_NAME[arm]}`;
    app.querySelector("#col-a-title")!.textContent = `Block ${ka.block}`;
    const colB = app.querySelector<HTMLElement>("#col-b-title")!;
    colB.textContent = kb ? `Block ${kb.block}` : "";
    colB.hidden = !kb;
    app.querySelector("#table-body")!.innerHTML = rows.map(([label, get]) =>
      `<tr><th scope="row">${label}</th><td class="num">${get(ka)}</td>${kb ? `<td class="num">${get(kb)}</td>` : ""}</tr>`).join("");
    selA.value = String(a);
    selB.value = b === null ? "" : String(b);
    for (const r of app.querySelectorAll<HTMLInputElement>("input[name=control]")) r.checked = r.value === arm;
    playState.textContent = state === "playing" ? `Playing: block ${a}` : state === "paused" ? `Paused at block ${a}` : state === "done" ? `Done: showed all ${blocks.length} blocks` : "Stopped";
    playBtn.textContent = state === "playing" ? "Pause" : "Play all blocks";
  }

  const playback = new Playback(blocks.length, 900, (i) => { a = ids[i]; update(); }, (s) => { state = s; update(); });
  const syncMotion = (): void => {
    if (reducedMotion.matches) playback.pause();
    playBtn.hidden = reducedMotion.matches;
    resetBtn.hidden = reducedMotion.matches;
  };
  reducedMotion.addEventListener("change", syncMotion);
  syncMotion();
  new ResizeObserver(() => drawChart(false)).observe(probe, { box: "border-box" });

  selA.addEventListener("change", () => { playback.pause(); a = Number(selA.value); update(); });
  selB.addEventListener("change", () => { b = selB.value === "" ? null : Number(selB.value); update(); });
  for (const r of app.querySelectorAll<HTMLInputElement>("input[name=control]")) {
    r.addEventListener("change", () => { if (r.checked) { arm = r.value === "uniform" ? "uniform" : "stratified"; writePrefs(PREFS_KEY, { control: arm }); update(); } });
  }
  playBtn.addEventListener("click", () => { if (state === "playing") playback.pause(); else { if (state === "done") playback.jump(0); playback.play(); } });
  resetBtn.addEventListener("click", () => playback.reset());
  app.querySelector("#go-inspect")!.addEventListener("click", () => {
    app.querySelector("#inspector")!.scrollIntoView({ behavior: reducedMotion.matches ? "auto" : "smooth", block: "start" });
    selA.focus({ preventScroll: true });
  });
  app.querySelector("#export")!.addEventListener("click", () => {
    const pick = [a, ...(b === null ? [] : [b])].map((id) => blocks.find((k) => k.block === id)!);
    const payload = {
      kind: "craig block record", fraction: "0.1", control: arm, validation: data.validation,
      blocks: pick.map((k) => ({ block: k.block, n: k.n, source: k.source, source_sha256: k.source_sha256, ...k[arm] })),
    };
    downloadJson(`study-028-block-${pick.map((k) => k.block).join("-vs-")}-${arm}.json`, payload, data, EXPORT_CLAIMS[arm]);
  });
  update();
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  if (!retrying) errorBox.hidden = true;
  try {
    const data = (await loadData()) as Site;
    render(data);
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Loaded";
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = [...document.querySelectorAll<HTMLElement>("h1")].find((item) => item.getClientRects().length > 0)!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    app.hidden = true;
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
