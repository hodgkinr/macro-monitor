const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const root = path.join(__dirname, "..");
const context = { window: {} };
vm.runInNewContext(fs.readFileSync(path.join(root, "assets/charting.js"), "utf8"), context);
const charts = context.window.MacroCharts;

test("multiseries charts include interactive, series-colored legends", () => {
  const html = charts.lineChart([
    { name: "Gold", className: "gold-series", values: [{ x: "2026-01-01", y: 100 }] },
    { name: "Silver", className: "silver-series", values: [{ x: "2026-01-01", y: 100 }] },
  ]);
  assert.match(html, /chart-legend/);
  assert.match(html, /data-series-toggle="0" aria-pressed="true"/);
  assert.match(html, /data-series-toggle="1" aria-pressed="true"/);
  assert.match(html, /stroke="var\(--gold\)"/);
  assert.match(html, /stroke="var\(--silver\)"/);
});

test("single-series charts omit the multiseries legend", () => {
  const html = charts.lineChart([{ name: "Gold", values: [{ x: "2026-01-01", y: 100 }] }]);
  assert.doesNotMatch(html, /chart-legend/);
});

test("cursor announcements remain outside normal layout flow", () => {
  const html = charts.lineChart([{ name: "Gold", values: [{ x: "2026-01-01", y: 100 }] }]);
  const css = fs.readFileSync(path.join(root, "assets/v11.css"), "utf8");
  const source = fs.readFileSync(path.join(root, "assets/charting.js"), "utf8");
  assert.match(html, /aria-live="polite"><\/div>/);
  assert.match(css, /\.chart-inspection-output\{position:absolute/);
  assert.match(source, /pointermove/);
  assert.match(source, /pointerType==='touch'/);
  assert.match(source, /keydown/);
  assert.match(source, /window\.innerWidth-bounds\.width-margin/);
  assert.match(source, /clearFloatingTooltips/);
});

test("charts include a floating tooltip and measure formatted axis labels", () => {
  const html = charts.lineChart([
    { name: "Gold", suffix: " USD", values: [{ x: "2026-01-01", y: 3000 }] },
    { name: "Silver", suffix: " USD", values: [{ x: "2026-01-01", y: 30 }] },
  ]);
  const small = charts.lineChart([{ name: "Score", values: [{ x: "2026-01-01", y: 1 }] }]);
  const large = charts.lineChart([{ name: "Gold", values: [{ x: "2026-01-01", y: 3000 }] }], { suffix: " USD" });
  const firstPlotX = output => Number(output.match(/class="gridline" x1="(\d+)"/)[1]);
  assert.match(html, /class="chart-tooltip" role="tooltip" hidden/);
  assert.match(html, /aria-describedby="inspect-chart-/);
  assert.ok(firstPlotX(large) > firstPlotX(small));
});

test("curve line dash attributes can be reflected in matching legend swatches", () => {
  const html = charts.lineChart([
    { name: "Latest", color: "#245b84", width: 3.5, values: [{ x: 0, y: 1 }] },
    { name: "Five sessions ago", color: "#79599a", dash: "12 6", width: 3, values: [{ x: 0, y: 2 }] },
  ]);
  assert.match(html, /stroke="#79599a" stroke-width="3" stroke-dasharray="12 6"/);
  assert.match(html, /stroke-dasharray="12 6"/);
});

test("TradingView embeds initialize on both pages with a provider fallback", () => {
  const app = fs.readFileSync(path.join(root, "assets/app.js"), "utf8");
  assert.match(app, /state\.page==="home"\|\|state\.page==="sp500"\)setupWidgets\(\)/);
  assert.match(app, /localStorage\.setItem\("theme".*state\.page==="home"\|\|state\.page==="sp500"\)setupWidgets\(\)/);
  assert.match(app, /TradingView is unavailable/);
  assert.match(app, /script\.addEventListener\("error",showFallback/);
  assert.doesNotMatch(app, /const eagerTradingView=tradingView/);
});

test("manifest and service worker retain an installable, updated app shell", () => {
  const manifest = JSON.parse(fs.readFileSync(path.join(root, "manifest.webmanifest"), "utf8"));
  const worker = fs.readFileSync(path.join(root, "service-worker.js"), "utf8");
  assert.equal(manifest.display, "standalone");
  assert.ok(manifest.icons.some(icon => icon.sizes === "192x192"));
  assert.ok(manifest.icons.some(icon => icon.sizes === "512x512"));
  assert.match(worker, /macro-monitor-shell-v5/);
});
