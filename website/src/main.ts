import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

type Arm = "constant" | "growing" | "equal_budget";
interface SeedRow { seed: number; constant: number; growing: number; equal_budget: number }
interface Bench extends StudyData {
  summary: { n_seeds: number; arms: Record<Arm, { mean: number; sd: number; predicted: number }> };
  per_seed: SeedRow[];
  schedules: Record<Arm, number[]>;
}

const PREFS_KEY = "s058-bench";
const SVG = "http://www.w3.org/2000/svg";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const fmt = (v: number) => v.toPrecision(4);
const ratioOf = (r: { growing: number; equal_budget: number }) => r.growing / r.equal_budget;

function el<K extends keyof SVGElementTagNameMap>(tag: K, attrs: Record<string, string | number>, text?: string): SVGElementTagNameMap[K] {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  return node;
}

function pairs(target: HTMLElement, rows: [string, string][]): void {
  target.replaceChildren();
  for (const [k, v] of rows) {
    const dt = document.createElement("dt");
    dt.textContent = k;
    const dd = document.createElement("dd");
    dd.textContent = v;
    dd.className = "mono";
    target.append(dt, dd);
  }
}

function drawLadder(data: Bench): void {
  const g = data.schedules.growing, e = data.schedules.equal_budget;
  const max = Math.max(...g, ...e);
  const W = 520, left = 40, right = 12, rung = 30, top = 22;
  const scale = (v: number) => ((W - left - right) * v) / max;
  const svg = el("svg", { viewBox: `0 0 ${W} ${top + rung * g.length + 28}`, role: "img", "aria-label": "Generation ladder: samples per generation, growing schedule from 600 to 6,000 against an equal 3,300, generations 1 to 10" });
  svg.append(el("text", { x: 0, y: 12, class: "lbl" }, "gen"));
  const eqX = left + scale(e[0]);
  g.forEach((gv, i) => {
    const y = top + i * rung;
    svg.append(el("text", { x: 0, y: y + 15, class: "lbl mono" }, String(i + 1)));
    svg.append(el("rect", { x: left, y, width: scale(gv), height: 11, class: gv < e[i] ? "bar-grow thin" : "bar-grow" }));
    svg.append(el("rect", { x: left + 0.75, y: y + 13.75, width: scale(e[i]) - 1.5, height: 9.5, class: "bar-eq" }));
  });
  const bottom = top + rung * g.length;
  svg.append(el("line", { x1: eqX, x2: eqX, y1: top - 6, y2: bottom, class: "rule" }));
  svg.append(el("text", { x: eqX + 4, y: bottom + 18, class: "lbl mono" }, "3,300, the equal split"));
  $("#ladder").replaceChildren(svg);
  const legend = document.createElement("p");
  legend.className = "legend";
  legend.innerHTML = '<span class="key key-thin"></span>growing, fewer samples than the equal split <span class="key key-grow"></span>growing, later generations <span class="key key-eq"></span>equal split';
  const scrollRegion = document.createElement("div");
  scrollRegion.className = "phone-schedule-region";
  scrollRegion.setAttribute("role", "region");
  scrollRegion.setAttribute("aria-label", "Samples per generation");
  scrollRegion.tabIndex = 0;
  scrollRegion.append(scheduleTable(g, e));
  $("#ladder").append(legend, scrollRegion);
}

function scheduleTable(growing: number[], equal: number[]): HTMLTableElement {
  const table = document.createElement("table");
  table.className = "phone-schedule";
  table.createCaption().textContent = "Samples per generation";
  const headings = table.createTHead().insertRow();
  for (const title of ["Generation", "Growing", "Equal split"]) {
    const heading = document.createElement("th");
    heading.scope = "col";
    heading.textContent = title;
    headings.append(heading);
  }
  const body = table.createTBody();
  growing.forEach((count, index) => {
    const row = body.insertRow();
    const heading = document.createElement("th");
    heading.scope = "row";
    heading.textContent = String(index + 1);
    row.append(heading);
    for (const value of [count, equal[index]]) {
      row.insertCell().textContent = value.toLocaleString("en-US");
    }
  });
  return table;
}

const compactErrorChart = matchMedia("(max-width: 760px)");

function drawStrip(data: Bench, selected: number): void {
  const rows = data.per_seed;
  const compact = compactErrorChart.matches;
  const W = compact ? 260 : 640;
  const H = 240, left = 48, bottom = 28, top = 12;
  const maxV = 0.11;
  const x = (i: number) => left + ((W - left - 12) * (i + 0.5)) / rows.length;
  const y = (v: number) => top + (H - top - bottom) * (1 - v / maxV);
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Per-seed test error, growing above equal split for every seed", width: W, height: H, class: compact ? "compact-error-chart" : "" });
  for (const t of [0, 0.05, 0.1]) {
    svg.append(el("line", { x1: left, x2: W - 12, y1: y(t), y2: y(t), class: "grid" }));
    svg.append(el("text", { x: left - 6, y: y(t) + 4, class: "lbl mono", "text-anchor": "end" }, t.toFixed(2)));
  }
  rows.forEach((r, i) => {
    if (r.seed === selected) svg.append(el("rect", { x: x(i) - (compact ? 4 : 11), y: top, width: compact ? 8 : 22, height: H - top - bottom, class: "sel-band" }));
    svg.append(el("line", { x1: x(i), x2: x(i), y1: y(r.equal_budget), y2: y(r.growing), class: "stem" }));
    svg.append(el("circle", { cx: x(i), cy: y(r.growing), r: compact ? 2.8 : 4.5, class: "dot-grow" }));
    svg.append(el("circle", { cx: x(i), cy: y(r.equal_budget), r: compact ? 2.5 : 4, class: "dot-eq" }));
    if (compact ? i % 10 === 0 : i % 5 === 0 || r.seed === selected) svg.append(el("text", { x: x(i), y: H - 8, class: "lbl mono", "text-anchor": "middle" }, String(r.seed)));
  });
  $("#strip").replaceChildren(svg);
}

function render(raw: StudyData): void {
  const data = raw as Bench;
  const seeds = data.per_seed;
  const bySeed = new Map(seeds.map((r) => [r.seed, r]));
  const example = seeds[0];
  const prefs = readPrefs(PREFS_KEY, { seed: example.seed, compare: "mean" });
  let selected = bySeed.has(Number(prefs.seed)) ? Number(prefs.seed) : example.seed;
  compactErrorChart.onchange = () => drawStrip(data, selected);
  let compare = typeof prefs.compare === "string" ? prefs.compare : "mean";

  $("#ex-seed").textContent = String(example.seed);
  drawLadder(data);
  pairs($("#ex-values"), [
    ["growing, test error", fmt(example.growing)],
    ["equal split, test error", fmt(example.equal_budget)],
    ["ratio for this seed", ratioOf(example).toFixed(3)],
  ]);

  const list = $("#seed-list");
  const buttons = seeds.map((r) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "seed mono";
    b.dataset.seed = String(r.seed);
    b.textContent = String(r.seed);
    b.addEventListener("click", () => select(r.seed));
    list.append(b);
    return b;
  });

  const sel = $<HTMLSelectElement>("#compare");
  const meanOpt = new Option(`${data.summary.n_seeds}-seed mean`, "mean");
  sel.append(meanOpt, ...seeds.map((r) => new Option(`seed ${r.seed}`, String(r.seed))));
  sel.addEventListener("change", () => { compare = sel.value; update(); });

  const compareRow = () => {
    if (compare !== "mean" && bySeed.has(Number(compare))) {
      const r = bySeed.get(Number(compare))!;
      return { kind: "seed", seed: r.seed, constant: r.constant, growing: r.growing, equal_budget: r.equal_budget, ratio_growing_to_equal: ratioOf(r) };
    }
    const a = data.summary.arms;
    const m = { constant: a.constant.mean, growing: a.growing.mean, equal_budget: a.equal_budget.mean };
    return { kind: "mean", ...m, ratio_growing_to_equal: ratioOf(m) };
  };

  function update(): void {
    const r = bySeed.get(selected)!;
    buttons.forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.seed) === selected)));
    $("#sel-seed").textContent = String(selected);
    pairs($("#evidence"), [
      ["growing, 600 m", fmt(r.growing)],
      ["equal split, 3,300", fmt(r.equal_budget)],
      ["constant, 600", fmt(r.constant)],
      ["ratio, growing to equal", ratioOf(r).toFixed(3)],
      ["rerun", "bitwise equal"],
    ]);
    if (compare === String(selected)) compare = "mean";
    sel.value = compare;
    const c = compareRow();
    const name = c.kind === "mean" ? `${data.summary.n_seeds}-seed mean` : `seed ${c.seed}`;
    const out = $("#compare-out");
    out.replaceChildren();
    const h = document.createElement("p");
    h.className = "compare-head";
    h.textContent = `Seed ${selected} against ${name}`;
    const dl = document.createElement("dl");
    dl.className = "pair-list";
    out.append(h, dl);
    pairs(dl, [
      [`growing, ${name}`, fmt(c.growing)],
      [`equal split, ${name}`, fmt(c.equal_budget)],
      [`ratio, ${name}`, c.ratio_growing_to_equal.toFixed(3)],
    ]);
    drawStrip(data, selected);
    writePrefs(PREFS_KEY, { seed: selected, compare });
  }

  function select(seed: number): void { selected = seed; update(); }

  const playState = $("#playstate");
  const playback = new Playback(seeds.length, 700, (i) => select(seeds[i].seed), (s) => { playState.textContent = s; });
  $("#play").addEventListener("click", () => playback.play());
  $("#pause").addEventListener("click", () => playback.pause());
  const syncMotion = () => { $("#play").hidden = reducedMotion.matches; $("#pause").hidden = reducedMotion.matches; };
  reducedMotion.addEventListener("change", syncMotion);
  syncMotion();

  $("#export").addEventListener("click", () => {
    const r = bySeed.get(selected)!;
    const c = compareRow();
    const kase = { kind: "seed", seed: r.seed, constant: r.constant, growing: r.growing, equal_budget: r.equal_budget, ratio_growing_to_equal: ratioOf(r) };
    downloadJson(`seed-${r.seed}-vs-${c.kind === "mean" ? "mean" : c.seed}.json`, { case: kase, compare: c, source: "results/extension-run-1/per_seed.json" }, data, ["C1", "C4", "C5", "C6", "C10"]);
  });

  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray((data as Bench).per_seed) || !(data as Bench).summary) throw new Error("unexpected data shape");
    render(data);
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
