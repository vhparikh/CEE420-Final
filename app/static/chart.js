// Connectivity-vs-investment line chart (Chart.js 4).
import { usd } from './util.js';

const SERIES = [
  ['path_greedy', 'Optimizer', 'optimizer', []],
  ['master_plan', '2017 Plan', 'plan', []],
  ['shortest_gap', 'Shortest gaps first', 'gap', []],
];

export class CurveChart {
  constructor(canvas, colors) {
    this.colors = { gap: '#b45309', baseline: '#6b7280', ...colors };
    this.unit = 'km';
    if (!window.Chart) return;
    Chart.defaults.font.family = getComputedStyle(document.body).fontFamily;
    Chart.defaults.color = '#4b5563';
    const fmtX = (v) => (this.unit === 'km' ? `${Number(v).toFixed(v < 10 ? 1 : 0)} km` : usd(v));
    this.chart = new Chart(canvas, {
      type: 'line',
      data: { datasets: [] },
      options: {
        responsive: true, maintainAspectRatio: false, animation: { duration: 300 },
        interaction: { mode: 'nearest', axis: 'x', intersect: false },
        scales: {
          x: { type: 'linear', min: 0, title: { display: true, text: 'Budget' }, ticks: { callback: fmtX, maxTicksLimit: 7 }, grid: { color: '#eef0f2' } },
          y: { title: { display: true, text: 'Connectivity' }, ticks: { callback: (v) => `${v}%` }, grid: { color: '#eef0f2' } },
        },
        plugins: {
          legend: { position: 'top', align: 'end', labels: { boxWidth: 14, boxHeight: 2, usePointStyle: false, padding: 12 } },
          tooltip: {
            callbacks: {
              title: (items) => (items.length ? `Budget ${fmtX(items[0].parsed.x)}` : ''),
              label: (c) => ` ${c.dataset.label}: ${c.parsed.y.toFixed(1)}%`,
            },
          },
        },
      },
    });
  }

  setData(curve, objective) {
    if (!this.chart) return;
    this.unit = curve.budget_unit === 'km' ? 'km' : 'usd';
    const xs = curve.budgets;
    const pts = (arr) => arr.map((y, i) => ({ x: xs[i], y: y * 100 }));
    const line = (label, data, color, extra = {}) => ({ label, data, borderColor: color, backgroundColor: color, borderWidth: 2.5, pointRadius: 2.5, pointHoverRadius: 5, tension: 0, ...extra });
    const ds = SERIES.filter(([k]) => curve.series[k]).map(([k, label, c]) => line(label, pts(curve.series[k]), this.colors[c]));
    const maxX = xs[xs.length - 1];
    ds.push(line('Today (baseline)', [{ x: 0, y: curve.baseline * 100 }, { x: maxX, y: curve.baseline * 100 }], this.colors.baseline, { borderDash: [6, 5], borderWidth: 1.5, pointRadius: 0, pointHoverRadius: 0 }));
    ds.push({ type: 'scatter', label: 'This scenario', data: [], backgroundColor: '#ffffff', borderColor: '#111827', borderWidth: 2.5, pointRadius: 7, pointHoverRadius: 8, pointStyle: 'rectRot' });
    this.chart.data.datasets = ds;
    this.chart.options.scales.x.max = maxX;
    this.chart.options.scales.x.title.text = this.unit === 'km' ? 'Budget (km of upgrades)' : `Budget (USD, ${curve.budget_unit.replace('usd_', '')} unit costs)`;
    this.chart.options.scales.y.title.text = objective?.kind === 'dd' ? '% destination pairs connected' : '% resident access';
    this.chart.update();
  }

  setMarker(x, y, label) {
    if (!this.chart) return;
    const ds = this.chart.data.datasets.find((d) => d.label === 'This scenario' || d.isMarker);
    if (!ds) return;
    ds.isMarker = true;
    ds.label = `This scenario (${label})`;
    const max = this.chart.options.scales.x.max;
    ds.data = [{ x: Math.min(x, max ?? x), y: y * 100 }];
    this.chart.update();
  }
}
