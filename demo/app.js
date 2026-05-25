// ──────────────────────────────────────────────────────────────────────────
// Indicators · Modern minimalist demo
// ──────────────────────────────────────────────────────────────────────────

const RANK_METRICS = [
    { label: 'Total GDP (USD bn)',       key: 'imf_gdp_usd_bn',          fmt: v => v.toLocaleString(undefined, { maximumFractionDigits: 1 }) },
    { label: 'GDP Growth (%)',           key: 'imf_gdp_growth_pct',      fmt: v => v.toFixed(2) + '%' },
    { label: 'Regime Durability (yrs)',  key: 'polity_durable',          fmt: v => v.toFixed(0) },
    { label: 'Government Effectiveness', key: 'wgi_govt_effectiveness',  fmt: v => (v >= 0 ? '+' : '') + v.toFixed(2) },
    { label: 'Liberal Democracy (V-Dem)',key: 'vdem_liberal_democracy',  fmt: v => v.toFixed(3) },
    { label: 'Polity Score',             key: 'polity_score',            fmt: v => v.toFixed(0) },
    { label: 'Rule of Law (WGI)',        key: 'wgi_rule_of_law',         fmt: v => (v >= 0 ? '+' : '') + v.toFixed(2) },
    { label: 'Inflation (%)',            key: 'imf_inflation_pct',       fmt: v => v.toFixed(2) + '%', ascending: true },
];

const FH_LABEL = { F: 'Free', PF: 'Partly Free', NF: 'Not Free' };
const FH_PILL  = { F: 'pill--good', PF: 'pill--warn', NF: 'pill--bad' };

const state = {
    data: [],
    countries: [],     // [{name, codes}]
    nameToCodes: {},   // {name: [code, ...]}
    selectedCountry: 'United States',
    selectedRankingCountry: 'United States',
    rankChart: null,
    econChart: null,
    polChart: null,
};

// ── Utility ─────────────────────────────────────────────────────────────────
const $ = sel => document.querySelector(sel);
const $$ = sel => Array.from(document.querySelectorAll(sel));

const ease = t => 1 - Math.pow(1 - t, 3); // easeOutCubic

function animateNumber(el, from, to, duration = 800, formatter = v => v.toFixed(2)) {
    const start = performance.now();
    function step(now) {
        const t = Math.min(1, (now - start) / duration);
        const v = from + (to - from) * ease(t);
        el.textContent = formatter(v);
        if (t < 1) requestAnimationFrame(step);
        else el.textContent = formatter(to);
    }
    requestAnimationFrame(step);
}

// ── Data loading ────────────────────────────────────────────────────────────
async function loadData() {
    const res = await fetch('data.json');
    if (!res.ok) throw new Error('Failed to load data.json');
    state.data = await res.json();

    // Build name → [codes] map, merging duplicate names from different coding systems
    const nameToCodes = {};
    const codeToName = {};
    for (const r of state.data) {
        const name = r.country_name || r.country_code;
        if (!nameToCodes[name]) nameToCodes[name] = [];
        if (!nameToCodes[name].includes(r.country_code)) {
            nameToCodes[name].push(r.country_code);
        }
        if (!codeToName[r.country_code]) codeToName[r.country_code] = name;
    }
    state.nameToCodes = nameToCodes;

    // Build country list deduplicated by name
    state.countries = Object.keys(nameToCodes)
        .map(name => ({ name, codes: nameToCodes[name] }))
        .sort((a, b) => a.name.localeCompare(b.name));

    const years = state.data.map(r => r.year);
    $('#stat-rows').textContent       = state.data.length.toLocaleString();
    $('#stat-countries').textContent  = state.countries.length;
    $('#stat-years').textContent      = `${Math.min(...years)}–${Math.max(...years)}`;
}

// ── Helper: get all codes for a country name ──────────────────────────────
function getCodes(name) {
    return state.nameToCodes[name] || [name];
}

// ── Chart defaults ──────────────────────────────────────────────────────────
function applyChartDefaults() {
    if (typeof Chart === 'undefined') return;
    Chart.defaults.font.family = "'Inter', -apple-system, BlinkMacSystemFont, sans-serif";
    Chart.defaults.font.size = 12;
    Chart.defaults.color = '#6b7280';
    Chart.defaults.borderColor = '#eef0f2';
    Chart.defaults.animation.duration = 700;
    Chart.defaults.animation.easing = 'easeOutCubic';
    Chart.defaults.plugins.legend.labels.boxWidth = 8;
    Chart.defaults.plugins.legend.labels.boxHeight = 8;
    Chart.defaults.plugins.legend.labels.usePointStyle = true;
    Chart.defaults.plugins.legend.labels.padding = 16;
    Chart.defaults.plugins.tooltip.backgroundColor = 'rgba(10,10,10,0.92)';
    Chart.defaults.plugins.tooltip.titleColor = '#fff';
    Chart.defaults.plugins.tooltip.bodyColor = '#e5e7eb';
    Chart.defaults.plugins.tooltip.borderColor = 'rgba(255,255,255,0.06)';
    Chart.defaults.plugins.tooltip.borderWidth = 1;
    Chart.defaults.plugins.tooltip.padding = 12;
    Chart.defaults.plugins.tooltip.cornerRadius = 8;
    Chart.defaults.plugins.tooltip.titleFont = { weight: '500', size: 12 };
    Chart.defaults.plugins.tooltip.bodyFont = { size: 12 };
    Chart.defaults.plugins.tooltip.displayColors = false;
}

// ── View: Global Rankings ───────────────────────────────────────────────────
function latestYearWith(metricKey) {
    let max = -Infinity;
    for (const r of state.data) {
        if (r[metricKey] != null && r.year > max) max = r.year;
    }
    return max === -Infinity ? null : max;
}

function isAggregate(r) {
    const name = r.country_name || '';
    return name.includes('(IMF agg.)') || name.includes('(agg.)');
}

function computeRank(countryName, metricKey, ascending = false) {
    const year = latestYearWith(metricKey);
    if (year == null) return { rank: null, total: 0, value: null, year: null };
    const codes = getCodes(countryName);
    const rows = state.data
        .filter(r => r.year === year && r[metricKey] != null && !isAggregate(r))
        .sort((a, b) => ascending ? a[metricKey] - b[metricKey] : b[metricKey] - a[metricKey]);
    const idx = rows.findIndex(r => codes.includes(r.country_code));
    if (idx === -1) return { rank: null, total: rows.length, value: null, year };
    return { rank: idx + 1, total: rows.length, value: rows[idx][metricKey], year };
}

function buildRankingsCountrySearch() {
    const input = $('#rank-country-search');
    const list = $('#rank-country-list');
    let focusIdx = -1;

    const initial = state.countries.find(c => c.name === state.selectedRankingCountry);
    if (initial) input.value = initial.name;

    function renderList(filter = '') {
        const q = filter.trim().toLowerCase();
        const matches = q
            ? state.countries.filter(c => c.name.toLowerCase().includes(q))
            : state.countries;
        const sliced = matches.slice(0, 80);
        list.innerHTML = sliced.map((c, i) => `
            <div class="suggest-item ${i === focusIdx ? 'is-focus' : ''}" data-name="${c.name}">
                <span>${c.name}</span><span class="code">${c.codes[0]}</span>
            </div>
        `).join('');
        list.classList.add('is-open');
    }

    input.addEventListener('focus', () => { focusIdx = -1; renderList(input.value); });
    input.addEventListener('input', () => { focusIdx = -1; renderList(input.value); });
    input.addEventListener('keydown', e => {
        const items = $$('#rank-country-list .suggest-item');
        if (e.key === 'ArrowDown') { e.preventDefault(); focusIdx = Math.min(items.length - 1, focusIdx + 1); renderList(input.value); }
        else if (e.key === 'ArrowUp') { e.preventDefault(); focusIdx = Math.max(0, focusIdx - 1); renderList(input.value); }
        else if (e.key === 'Enter' && items[focusIdx]) {
            const name = items[focusIdx].dataset.name;
            const c = state.countries.find(x => x.name === name);
            input.value = c.name;
            list.classList.remove('is-open');
            state.selectedRankingCountry = name;
            renderRankings();
        } else if (e.key === 'Escape') {
            list.classList.remove('is-open');
        }
    });
    list.addEventListener('click', e => {
        const item = e.target.closest('.suggest-item');
        if (!item) return;
        const name = item.dataset.name;
        const c = state.countries.find(x => x.name === name);
        input.value = c.name;
        list.classList.remove('is-open');
        state.selectedRankingCountry = name;
        renderRankings();
    });
    document.addEventListener('click', e => {
        if (!e.target.closest('.select-wrap')) list.classList.remove('is-open');
    });
}

function renderRankings() {
    const country = state.countries.find(c => c.name === state.selectedRankingCountry);
    if (!country) return;

    // Compute ranks for every metric
    const results = RANK_METRICS.map(m => {
        const r = computeRank(country.name, m.key, m.ascending);
        return { ...m, ...r };
    });

    // Use the most common year as the snapshot label
    const yearCounts = {};
    results.forEach(r => { if (r.year != null) yearCounts[r.year] = (yearCounts[r.year] || 0) + 1; });
    const bestYear = Object.entries(yearCounts).sort((a, b) => b[1] - a[1])[0];
    $('#rank-year').textContent = bestYear ? bestYear[0] : '—';

    // ── Chart ──────────────────────────────────────────────────────────
    if (state.rankChart) state.rankChart.destroy();
    const ctx = $('#rank-chart').getContext('2d');

    // Filter to metrics where we have a rank
    const chartData = results.filter(r => r.rank != null);
    const labels = chartData.map(r => r.label);
    const ranks  = chartData.map(r => r.rank);
    const totals = chartData.map(r => r.total);

    // Build a gradient that goes from good (short bar) to worse (longer bar)
    const maxRank = Math.max(...ranks, 1);

    state.rankChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label: 'Rank (1 = best)',
                data: ranks,
                backgroundColor: ranks.map(r => {
                    const t = (r - 1) / Math.max(maxRank - 1, 1);
                    return t < 0.25 ? '#10b981' : t < 0.5 ? '#f59e0b' : '#ef4444';
                }),
                borderRadius: 4,
                borderSkipped: false,
                barThickness: 14,
            }],
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: ctx => {
                            const i = ctx.dataIndex;
                            return `Rank #${ranks[i]} of ${totals[i]} countries · ${chartData[i].fmt(chartData[i].value)}`;
                        },
                    },
                },
            },
            scales: {
                x: {
                    reverse: true,
                    min: 1,
                    max: maxRank + 2,
                    grid: { color: '#f3f4f6', drawTicks: false },
                    border: { display: false },
                    ticks: {
                        stepSize: 1,
                        padding: 8,
                        callback: v => v <= maxRank ? '#' + v : '',
                    },
                    title: {
                        display: true,
                        text: '← Better rank                    Worse rank →',
                        color: '#9ca3af',
                        font: { size: 10 },
                    },
                },
                y: {
                    grid: { display: false },
                    border: { display: false },
                    ticks: {
                        autoSkip: false,
                        padding: 8,
                        font: { size: 12, weight: '500' },
                        color: '#1f2937',
                    },
                },
            },
            animation: { duration: 800, easing: 'easeOutCubic' },
        },
    });

    // ── Table ──────────────────────────────────────────────────────────
    const tbl = $('#rank-table');
    tbl.innerHTML = results.map((r, i) => {
        const rankStr = r.rank != null ? `#${r.rank} of ${r.total}` : '—';
        const valStr = r.value != null ? r.fmt(r.value) : '—';
        let pillCls = '';
        if (r.rank != null) {
            const pct = r.rank / r.total;
            pillCls = pct <= 0.25 ? 'pill--good' : pct <= 0.5 ? 'pill--warn' : 'pill--bad';
        }
        return `
            <div class="rank-row" style="animation: fadeUp 0.4s ${i * 0.03}s var(--ease) backwards;">
                <span class="rank-name">${r.label}</span>
                <span class="rank-val">${valStr}</span>
                <span class="rank-pos"><span class="pill ${pillCls}">${rankStr}</span></span>
            </div>`;
    }).join('');
}

// ── View: Country Deep-Dive ─────────────────────────────────────────────────
function buildCountrySearch() {
    const input = $('#country-search');
    const list = $('#country-list');
    let focusIdx = -1;

    const initial = state.countries.find(c => c.name === state.selectedCountry);
    if (initial) input.value = initial.name;

    function renderList(filter = '') {
        const q = filter.trim().toLowerCase();
        const matches = q
            ? state.countries.filter(c => c.name.toLowerCase().includes(q) || c.codes.some(co => co.toLowerCase().includes(q)))
            : state.countries;
        const sliced = matches.slice(0, 80);
        list.innerHTML = sliced.map((c, i) => `
            <div class="suggest-item ${i === focusIdx ? 'is-focus' : ''}" data-name="${c.name}">
                <span>${c.name}</span><span class="code">${c.codes[0]}</span>
            </div>
        `).join('');
        list.classList.add('is-open');
    }

    input.addEventListener('focus', () => { focusIdx = -1; renderList(input.value); });
    input.addEventListener('input', () => { focusIdx = -1; renderList(input.value); });
    input.addEventListener('keydown', e => {
        const items = $$('#country-list .suggest-item');
        if (e.key === 'ArrowDown') { e.preventDefault(); focusIdx = Math.min(items.length - 1, focusIdx + 1); renderList(input.value); }
        else if (e.key === 'ArrowUp') { e.preventDefault(); focusIdx = Math.max(0, focusIdx - 1); renderList(input.value); }
        else if (e.key === 'Enter' && items[focusIdx]) {
            const name = items[focusIdx].dataset.name;
            const c = state.countries.find(x => x.name === name);
            input.value = c.name;
            list.classList.remove('is-open');
            state.selectedCountry = c.name;
            renderCountry();
        } else if (e.key === 'Escape') {
            list.classList.remove('is-open');
        }
    });
    list.addEventListener('click', e => {
        const item = e.target.closest('.suggest-item');
        if (!item) return;
        const name = item.dataset.name;
        const c = state.countries.find(x => x.name === name);
        input.value = c.name;
        list.classList.remove('is-open');
        state.selectedCountry = c.name;
        renderCountry();
    });
    document.addEventListener('click', e => {
        if (!e.target.closest('.select-wrap')) list.classList.remove('is-open');
    });
}

function renderCountry() {
    const codes = getCodes(state.selectedCountry);
    const rows = state.data
        .filter(r => codes.includes(r.country_code))
        .sort((a, b) => a.year - b.year);
    if (!rows.length) return;

    // Snapshot — pick the latest row that has at least one of the snapshot metrics
    const snapKeys = ['imf_gdp_usd_bn', 'fh_status', 'wgi_govt_effectiveness'];
    const withSnap = rows.filter(r => snapKeys.some(k => r[k] != null));
    const snap = withSnap.length ? withSnap[withSnap.length - 1] : rows[rows.length - 1];

    $('#snap-year').textContent = snap.year;

    // GDP metric
    const gdpEl = $('#m-gdp');
    if (snap.imf_gdp_usd_bn != null) {
        animateNumber(gdpEl, 0, snap.imf_gdp_usd_bn, 900,
            v => v.toLocaleString(undefined, { maximumFractionDigits: 1 }));
    } else {
        gdpEl.textContent = '—';
    }

    // Find prior year GDP for trend pill
    const gdpFoot = $('#m-gdp-foot');
    const prior = rows.filter(r => r.year < snap.year && r.imf_gdp_usd_bn != null).pop();
    if (snap.imf_gdp_usd_bn != null && prior) {
        const delta = ((snap.imf_gdp_usd_bn - prior.imf_gdp_usd_bn) / prior.imf_gdp_usd_bn) * 100;
        const cls = delta >= 0 ? 'pill--good' : 'pill--bad';
        const sign = delta >= 0 ? '↑' : '↓';
        gdpFoot.innerHTML = `<span class="pill ${cls}">${sign} ${Math.abs(delta).toFixed(1)}%</span> vs ${prior.year}`;
    } else { gdpFoot.textContent = ''; }

    // FH status
    const statusEl = $('#m-status');
    const statusFoot = $('#m-status-foot');
    if (snap.fh_status) {
        statusEl.textContent = FH_LABEL[snap.fh_status] || snap.fh_status;
        statusFoot.innerHTML = `<span class="pill ${FH_PILL[snap.fh_status] || ''}">${snap.fh_status}</span> Freedom House`;
    } else { statusEl.textContent = '—'; statusFoot.textContent = ''; }

    // Govt effectiveness
    const govtEl = $('#m-govt');
    const govtFoot = $('#m-govt-foot');
    if (snap.wgi_govt_effectiveness != null) {
        animateNumber(govtEl, 0, snap.wgi_govt_effectiveness, 900,
            v => (v >= 0 ? '+' : '') + v.toFixed(2));
        const v = snap.wgi_govt_effectiveness;
        const cls = v >= 0.5 ? 'pill--good' : v >= -0.5 ? 'pill--warn' : 'pill--bad';
        govtFoot.innerHTML = `<span class="pill ${cls}">WGI</span> Range −2.5 to +2.5`;
    } else { govtEl.textContent = '—'; govtFoot.textContent = ''; }

    // Charts
    const hist = rows.filter(r => r.year >= 1996);
    drawEconChart(hist);
    drawPolChart(hist);
}

function drawEconChart(rows) {
    const ctx = $('#econ-chart').getContext('2d');
    if (state.econChart) state.econChart.destroy();

    const labels = rows.map(r => r.year);
    const gdp = rows.map(r => r.imf_gdp_usd_bn ?? null);
    const grw = rows.map(r => r.imf_gdp_growth_pct ?? null);

    // soft fill gradient under GDP line
    const fill = ctx.createLinearGradient(0, 0, 0, 400);
    fill.addColorStop(0, 'rgba(10,10,10,0.10)');
    fill.addColorStop(1, 'rgba(10,10,10,0.0)');

    state.econChart = new Chart(ctx, {
        data: {
            labels,
            datasets: [
                {
                    type: 'line',
                    label: 'GDP (USD bn)',
                    data: gdp,
                    yAxisID: 'y',
                    borderColor: '#0a0a0a',
                    backgroundColor: fill,
                    borderWidth: 2.2,
                    pointRadius: 0,
                    pointHoverRadius: 5,
                    pointHoverBackgroundColor: '#0a0a0a',
                    pointHoverBorderColor: '#fff',
                    pointHoverBorderWidth: 2,
                    tension: 0.3,
                    fill: true,
                    spanGaps: true,
                },
                {
                    type: 'line',
                    label: 'Growth (%)',
                    data: grw,
                    yAxisID: 'y1',
                    borderColor: '#9ca3af',
                    backgroundColor: 'transparent',
                    borderDash: [4, 4],
                    borderWidth: 1.6,
                    pointRadius: 0,
                    pointHoverRadius: 4,
                    pointHoverBackgroundColor: '#9ca3af',
                    tension: 0.3,
                    spanGaps: true,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: 'index', intersect: false },
            plugins: {
                legend: { position: 'bottom', align: 'end' },
                tooltip: {
                    callbacks: {
                        label: ctx => {
                            const v = ctx.parsed.y;
                            if (v == null) return '';
                            return ctx.dataset.label + ': ' +
                                (ctx.dataset.label.includes('%')
                                    ? v.toFixed(2) + '%'
                                    : v.toLocaleString(undefined, { maximumFractionDigits: 1 }));
                        },
                    },
                },
            },
            scales: {
                x: { grid: { display: false }, border: { display: false }, ticks: { maxTicksLimit: 10 } },
                y: {
                    position: 'left',
                    title: { display: true, text: 'GDP (USD bn)', color: '#9ca3af', font: { size: 10 } },
                    grid: { color: '#f3f4f6' }, border: { display: false },
                },
                y1: {
                    position: 'right',
                    title: { display: true, text: 'Growth (%)', color: '#9ca3af', font: { size: 10 } },
                    grid: { display: false }, border: { display: false },
                },
            },
        },
    });
}

function drawPolChart(rows) {
    const ctx = $('#pol-chart').getContext('2d');
    if (state.polChart) state.polChart.destroy();

    const labels = rows.map(r => r.year);
    const vdem = rows.map(r => r.vdem_liberal_democracy ?? null);
    const polity = rows.map(r => r.polity_score ?? null);

    state.polChart = new Chart(ctx, {
        data: {
            labels,
            datasets: [
                {
                    type: 'line',
                    label: 'V-Dem Liberal Democracy',
                    data: vdem,
                    yAxisID: 'y',
                    borderColor: '#0a0a0a',
                    backgroundColor: 'transparent',
                    borderWidth: 2.2,
                    pointRadius: 0,
                    pointHoverRadius: 5,
                    pointHoverBackgroundColor: '#0a0a0a',
                    tension: 0.3,
                    spanGaps: true,
                },
                {
                    type: 'line',
                    label: 'Polity Score',
                    data: polity,
                    yAxisID: 'y1',
                    borderColor: '#9ca3af',
                    borderDash: [4, 4],
                    backgroundColor: 'transparent',
                    borderWidth: 1.6,
                    pointRadius: 0,
                    pointHoverRadius: 4,
                    pointHoverBackgroundColor: '#9ca3af',
                    tension: 0.3,
                    spanGaps: true,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: 'index', intersect: false },
            plugins: {
                legend: { position: 'bottom', align: 'end' },
            },
            scales: {
                x: { grid: { display: false }, border: { display: false }, ticks: { maxTicksLimit: 10 } },
                y: {
                    position: 'left', min: 0, max: 1,
                    title: { display: true, text: 'V-Dem (0–1)', color: '#9ca3af', font: { size: 10 } },
                    grid: { color: '#f3f4f6' }, border: { display: false },
                },
                y1: {
                    position: 'right', min: -10, max: 10,
                    title: { display: true, text: 'Polity (-10 / +10)', color: '#9ca3af', font: { size: 10 } },
                    grid: { display: false }, border: { display: false },
                },
            },
        },
    });
}

// ── Navigation ──────────────────────────────────────────────────────────────
function setupNav() {
    $$('.nav-item').forEach(btn => {
        btn.addEventListener('click', () => {
            const view = btn.dataset.view;
            $$('.nav-item').forEach(b => b.classList.toggle('is-active', b === btn));
            $$('.view').forEach(v => v.classList.remove('is-active'));
            const target = $('#view-' + view);
            target.classList.add('is-active');
            // Re-trigger fade-up animation
            target.style.animation = 'none';
            void target.offsetWidth;
            target.style.animation = '';
            // Charts may need a resize after being hidden
            setTimeout(() => {
                if (view === 'rankings' && state.rankChart) state.rankChart.resize();
                if (view === 'country') {
                    state.econChart && state.econChart.resize();
                    state.polChart && state.polChart.resize();
                }
            }, 50);
        });
    });
}

// ── Init ────────────────────────────────────────────────────────────────────
async function init() {
    applyChartDefaults();
    try {
        await loadData();
    } catch (err) {
        $('#loader').innerHTML = `
            <div style="max-width:420px;text-align:center;color:#ef4444;font-size:13px;">
                <div style="margin-bottom:8px;font-weight:600;">Could not load data.json</div>
                <div style="color:#6b7280;">Run a local web server in this folder. From the demo/ directory:<br>
                <code style="background:#f3f4f6;padding:2px 6px;border-radius:4px;font-size:12px;">python3 -m http.server 8000</code></div>
            </div>`;
        return;
    }
    buildRankingsCountrySearch();
    buildCountrySearch();
    setupNav();
    renderRankings();
    renderCountry();

    // Hide loader with a short delay so the fade is perceivable
    setTimeout(() => $('#loader').classList.add('is-hidden'), 200);
}

document.addEventListener('DOMContentLoaded', init);
