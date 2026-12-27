(function () {
'use strict';
var S = JSON.parse(document.getElementById('snapshot-data').textContent);
var A = JSON.parse(document.getElementById('analyses-data').textContent);
var REG = S.regions, ZONES = S.zones, G = S.globe, MONTHS = S.months, META = S.meta;
var ERRORS = [];
window.addEventListener('error', function (e) { ERRORS.push(String(e.message || e.error)); });
var oldWarn = console.error;
console.error = function () { ERRORS.push(Array.prototype.join.call(arguments, ' ')); oldWarn.apply(console, arguments); };

var state = {
  lang: (localStorage.getItem('ceres.defaultLang') || 'ar'),
  screen: 'overview',
  series: { region: 'egypt', vari: 'net' },
  compare: { metric: 'net' },
  analysis: { section: 'all', q: '' }
};

function isAr() { return state.lang === 'ar'; }
function L(ar, en) { return isAr() ? ar : en; }
function u(k) { var v = UI[k]; return v ? L(v[0], v[1]) : k; }
function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]; }); }
function fmt(v, nd) {
  if (v === null || v === undefined || (typeof v === 'number' && !isFinite(v))) return '—';
  nd = (nd === undefined) ? 2 : nd;
  return Number(v).toLocaleString('en-US', { minimumFractionDigits: nd, maximumFractionDigits: nd });
}
function mean(a) { var s = 0, n = 0; for (var i = 0; i < a.length; i++) { if (a[i] !== null && a[i] !== undefined) { s += a[i]; n++; } } return n ? s / n : null; }
var EXTRA = { abs_sw: { ar: 'الإشعاع الشمسي الممتص', en: 'Absorbed shortwave (rsdt − rsut)', units: 'W m-2' } };
function varName(v) { var m = META.vars[v] || EXTRA[v]; return m ? L(m.ar, m.en) : v; }
function varUnit(v) { var m = META.vars[v] || EXTRA[v]; return m ? prettyUnit(m.units) : ''; }
function prettyUnit(x) { return String(x).replace('W m-2', 'W m\u207b\u00b2'); }
function explain(ar, en) {
  return '<details class="explain"><summary>' + L('شرح مبسط', 'Plain explanation') + '</summary><p>' + L(ar, en) + '</p></details>';
}
var UI = {
  tabs: [['overview', 'نظرة عامة', 'Overview'], ['series', 'السلاسل', 'Series'], ['compare', 'المقارنة', 'Comparison'],
         ['sim', 'المحاكاة', 'Simulation'], ['analyses', 'التحليلات المرقّمة', 'Numbered analyses'], ['sources', 'المصادر والمنهج', 'Sources and method']],
  lang: ['اللغة', 'Language'], dflt: ['اللغة الافتراضية', 'Default language'],
  varSel: ['المتغيّر', 'Variable'], regSel: ['المنطقة', 'Region'], metricSel: ['المقياس', 'Metric'],
  mean: ['المتوسط', 'Mean'], min: ['أدنى قيمة', 'Minimum'], max: ['أعلى قيمة', 'Maximum'],
  trend: ['الاتجاه لكل عقد', 'Trend per decade'], r2: ['معامل التحديد r²', 'r² of the fit'],
  annual: ['المتوسطات السنوية', 'Annual means'], year: ['السنة', 'Year'], value: ['القيمة', 'Value'],
  cells: ['الخلايا', 'Cells'], box: ['الصندوق', 'Box'], area: ['المساحة (درجات)', 'Extent (degrees)'],
  section: ['القسم', 'Section'], all: ['كل الأقسام', 'All sections'], search: ['بحث في العنوان والنص', 'Search titles and text'],
  count: ['عدد التحليلات المعروضة', 'Analyses shown'], fig: ['الأرقام المحسوبة', 'Computed figures'],
  formula: ['المعادلة بالأرقام', 'Formula with the numbers'], assumption: ['الافتراض', 'Assumption'],
  conclusion: ['الخلاصة', 'Conclusion'], measured: ['مقيس', 'measured'], projected: ['متوقع', 'projected'],
  measuredNote: ['من البيانات المقيسة', 'from the measured data'],
  reverse: ['الحساب العكسي', 'Reverse calculation'], inputs: ['المدخلات', 'Inputs'], outputs: ['المخرجات', 'Outputs']
};

/* ---------------- SVG chart helpers ---------------- */
function axisTicks(min, max, n) {
  var span = max - min, step = Math.pow(10, Math.floor(Math.log(span / n) / Math.LN10));
  var err = span / n / step;
  if (err >= 7.5) step *= 10; else if (err >= 3.5) step *= 5; else if (err >= 1.5) step *= 2;
  var t = [], v = Math.ceil(min / step) * step;
  for (; v <= max + 1e-9; v += step) t.push(Math.round(v * 1e6) / 1e6);
  return t;
}
function niceRange(vals) {
  var mn = Infinity, mx = -Infinity;
  for (var i = 0; i < vals.length; i++) { var v = vals[i]; if (v === null || v === undefined || !isFinite(v)) continue; if (v < mn) mn = v; if (v > mx) mx = v; }
  if (mn === Infinity) { mn = 0; mx = 1; }
  if (mn === mx) { mn -= 1; mx += 1; }
  var pad = (mx - mn) * 0.08;
  return [mn - pad, mx + pad];
}
function svgLine(opts) {
  var W = 860, H = opts.height || 300, m = { t: 14, r: 16, b: 30, l: 54 };
  var series = opts.series, n = opts.n, xlab = opts.xlab || [];
  var all = [];
  series.forEach(function (s) { all = all.concat(s.values); });
  var r = opts.range || niceRange(all);
  var iw = W - m.l - m.r, ih = H - m.t - m.b;
  var X = function (i) { return m.l + (n <= 1 ? 0 : iw * i / (n - 1)); };
  var Y = function (v) { return m.t + ih * (1 - (v - r[0]) / (r[1] - r[0])); };
  var out = ['<svg class="chart" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(opts.aria || '') + '">'];
  axisTicks(r[0], r[1], 5).forEach(function (t) {
    out.push('<line x1="' + m.l + '" x2="' + (W - m.r) + '" y1="' + Y(t).toFixed(1) + '" y2="' + Y(t).toFixed(1) + '" stroke="#e6e0d4" stroke-width="1"/>');
    out.push('<text class="numtx" x="' + (m.l - 8) + '" y="' + (Y(t) + 4).toFixed(1) + '" font-size="11" fill="#5c6675" text-anchor="end">' + fmt(t, Math.abs(t) < 10 ? 1 : 0) + '</text>');
  });
  (opts.xTicks || []).forEach(function (t) {
    out.push('<line x1="' + X(t.i).toFixed(1) + '" x2="' + X(t.i).toFixed(1) + '" y1="' + m.t + '" y2="' + (H - m.b) + '" stroke="#efe9dd"/>');
    out.push('<text x="' + X(t.i).toFixed(1) + '" y="' + (H - m.b + 16) + '" font-size="11" fill="#5c6675" text-anchor="middle">' + esc(t.label) + '</text>');
  });
  series.forEach(function (s) {
    var d = '', started = false;
    for (var i = 0; i < s.values.length; i++) {
      var v = s.values[i];
      if (v === null || v === undefined || !isFinite(v)) { started = false; continue; }
      d += (started ? ' L' : ' M') + X(i).toFixed(1) + ' ' + Y(v).toFixed(1);
      started = true;
    }
    if (s.dash) out.push('<path d="' + d + '" fill="none" stroke="' + s.color + '" stroke-width="' + (s.width || 1.6) + '" stroke-dasharray="6 4"/>');
    else out.push('<path d="' + d + '" fill="none" stroke="' + s.color + '" stroke-width="' + (s.width || 1.6) + '"/>');
  });
  out.push('</svg>');
  var lg = '<div class="legend">' + series.map(function (s) { return '<span><i style="background:' + s.color + '"></i>' + esc(s.name) + '</span>'; }).join('') + '</div>';
  return out.join('') + lg;
}
function svgBars(opts) {
  var items = opts.items, W = 860, H = opts.height || Math.max(220, items.length * 22 + 50);
  var m = { t: 12, r: 60, b: 26, l: opts.labelWidth || 150 };
  var vals = items.map(function (d) { return d.value; });
  var r = opts.range || niceRange(vals.concat([0]));
  var iw = W - m.l - m.r, ih = H - m.t - m.b;
  var zero = m.l + iw * (0 - r[0]) / (r[1] - r[0]);
  var out = ['<svg class="chart" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(opts.aria || '') + '">'];
  out.push('<line x1="' + zero.toFixed(1) + '" x2="' + zero.toFixed(1) + '" y1="' + m.t + '" y2="' + (H - m.b) + '" stroke="#c9c2b4"/>');
  var bh = Math.max(8, ih / items.length - 4);
  items.forEach(function (d, i) {
    var y = m.t + i * (ih / items.length);
    var x = d.value >= 0 ? zero : m.l + iw * (d.value - r[0]) / (r[1] - r[0]);
    var w = Math.abs(m.l + iw * (d.value - r[0]) / (r[1] - r[0]) - zero);
    out.push('<rect x="' + x.toFixed(1) + '" y="' + y.toFixed(1) + '" width="' + Math.max(1, w).toFixed(1) + '" height="' + bh.toFixed(1) + '" fill="' + (d.color || (d.value >= 0 ? '#2f7d4f' : '#a4342b')) + '" rx="2"/>');
    out.push('<text class="lbltx" x="' + (m.l - 8) + '" y="' + (y + bh * 0.72).toFixed(1) + '" font-size="11.5" fill="#1d2430" text-anchor="end">' + esc(d.label) + '</text>');
    out.push('<text class="numtx" x="' + (Math.max(x, zero) + w + 6).toFixed(1) + '" y="' + (y + bh * 0.72).toFixed(1) + '" font-size="11" fill="#5c6675">' + fmt(d.value, opts.nd === undefined ? 1 : opts.nd) + '</text>');
  });
  out.push('</svg>');
  return out.join('');
}
function colorScale(v, lo, hi, kind) {
  if (v === null || v === undefined || !isFinite(v)) return '#f0ece4';
  var t = Math.max(0, Math.min(1, (v - lo) / (hi - lo)));
  if (kind === 'net') {
    if (t < 0.5) { var u = t / 0.5; return 'rgb(' + Math.round(164 + (247 - 164) * u) + ',' + Math.round(52 + (244 - 52) * u) + ',' + Math.round(43 + (232 - 43) * u) + ')'; }
    var w = (t - 0.5) / 0.5; return 'rgb(' + Math.round(247 + (31 - 247) * w) + ',' + Math.round(244 + (111 - 244) * w) + ',' + Math.round(232 + (139 - 232) * w) + ')';
  }
  var c1 = [252, 244, 226], c2 = [120, 60, 20];
  return 'rgb(' + Math.round(c1[0] + (c2[0] - c1[0]) * t) + ',' + Math.round(c1[1] + (c2[1] - c1[1]) * t) + ',' + Math.round(c1[2] + (c2[2] - c1[2]) * t) + ')';
}
function svgHeat(field, lat, lon, opts) {
  var step = 2; /* aggregate 2-degree snapshot cells to 4-degree blocks */
  var W = 860, H = 420, m = { t: 8, r: 8, b: 18, l: 8 };
  var iw = W - m.l - m.r, ih = H - m.t - m.b;
  var nx = Math.floor(lon.length / step), ny = Math.floor(lat.length / step);
  var cw = iw / nx, ch = ih / ny;
  var vals = [];
  for (var i = 0; i < lat.length; i++) for (var j = 0; j < lon.length; j++) { var v = field[i][j]; if (v !== null && isFinite(v)) vals.push(v); }
  vals.sort(function (a, b) { return a - b; });
  var lo = opts.lo !== undefined ? opts.lo : vals[Math.floor(vals.length * 0.02)];
  var hi = opts.hi !== undefined ? opts.hi : vals[Math.floor(vals.length * 0.98)];
  var out = ['<svg class="chart" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(opts.aria || '') + '">'];
  for (var bi = 0; bi < ny; bi++) {
    for (var bj = 0; bj < nx; bj++) {
      var s = 0, n = 0;
      for (var di = 0; di < step; di++) for (var dj = 0; dj < step; dj++) {
        var ii = bi * step + di, jj = bj * step + dj;
        if (ii < lat.length && jj < lon.length) { var vv = field[ii][jj]; if (vv !== null && isFinite(vv)) { s += vv; n++; } }
      }
      var val = n ? s / n : null;
      var x = m.l + bj * cw, y = m.t + (ny - 1 - bi) * ch;
      out.push('<rect x="' + x.toFixed(1) + '" y="' + y.toFixed(1) + '" width="' + (cw + 0.4).toFixed(1) + '" height="' + (ch + 0.4).toFixed(1) + '" fill="' + colorScale(val, lo, hi, opts.kind) + '"><title>' + esc(L('خط عرض ', 'lat ') + (lat[bi * step] || '') + ', ' + L('طول ', 'lon ') + (lon[bj * step] || '') + ': ' + fmt(val, 1) + ' ' + (opts.unit || '')) + '</title></rect>');
    }
  }
  out.push('<text x="' + (m.l + 4) + '" y="' + (H - 5) + '" font-size="10.5" fill="#5c6675">180°W</text>');
  out.push('<text x="' + (m.l + iw / 2 - 12) + '" y="' + (H - 5) + '" font-size="10.5" fill="#5c6675">0°</text>');
  out.push('<text x="' + (W - m.r - 34) + '" y="' + (H - 5) + '" font-size="10.5" fill="#5c6675">180°E</text>');
  out.push('</svg>');
  var grad = 'linear-gradient(90deg,' + colorScale(lo, lo, hi, opts.kind) + ',' + colorScale((lo + hi) / 2, lo, hi, opts.kind) + ',' + colorScale(hi, lo, hi, opts.kind) + ')';
  return out.join('') + '<div class="scale"><span>' + fmt(lo, 1) + '</span><span class="bar" style="background:' + grad + '"></span><span>' + fmt(hi, 1) + ' ' + (opts.unit || '') + '</span></div>';
}
function spark(values, color) {
  var vals = values.filter(function (v) { return v !== null && isFinite(v); });
  if (!vals.length) return '';
  var mn = Math.min.apply(null, vals), mx = Math.max.apply(null, vals);
  var W = 240, H = 34, n = values.length;
  var pts = [];
  for (var i = 0; i < n; i++) {
    var v = values[i]; if (v === null || !isFinite(v)) continue;
    pts.push((W * i / (n - 1)).toFixed(1) + ',' + (H - 3 - (H - 6) * (v - mn) / (mx - mn || 1)).toFixed(1));
  }
  return '<svg class="spark" viewBox="0 0 ' + W + ' ' + H + '" preserveAspectRatio="none" aria-hidden="true"><polyline fill="none" stroke="' + (color || '#b5651d') + '" stroke-width="1.4" points="' + pts.join(' ') + '"/></svg>';
}
function xTicksForMonths(n) {
  var t = [], last = -1;
  for (var i = 0; i < n; i++) {
    var y = parseInt(MONTHS[i].slice(0, 4), 10), mo = MONTHS[i].slice(5);
    if (mo === '01' && y !== last) { t.push({ i: i, label: String(y) }); last = y; }
  }
  return t.filter(function (_, k) { return k % 5 === 0; });
}

/* ---------------- shared computations ---------------- */
function annualOf(regionKey, v) {
  var d = regionKey === 'globe' ? G.annual[v] : REG[regionKey].annual[v];
  return S.years.map(function (y) { return d[String(y)]; });
}
function seriesOf(regionKey, v) {
  return regionKey === 'globe' ? G.series[v] : REG[regionKey].series[v];
}
function linfit(xs, ys) {
  var n = 0, sx = 0, sy = 0, sxx = 0, sxy = 0;
  for (var i = 0; i < xs.length; i++) { var y = ys[i]; if (y === null || !isFinite(y)) continue; n++; sx += xs[i]; sy += y; sxx += xs[i] * xs[i]; sxy += xs[i] * y; }
  if (n < 3) return null;
  var den = n * sxx - sx * sx; if (!den) return null;
  var slope = (n * sxy - sx * sy) / den, icpt = (sy - slope * sx) / n;
  var ssr = 0, sst = 0, my = sy / n;
  for (var j = 0; j < xs.length; j++) { var yy = ys[j]; if (yy === null || !isFinite(yy)) continue; var pr = icpt + slope * xs[j]; ssr += (yy - pr) * (yy - pr); sst += (yy - my) * (yy - my); }
  return { slope: slope, intercept: icpt, r2: sst ? 1 - ssr / sst : null, n: n };
}
function regionName(k) { return k === 'globe' ? L('الكرة الأرضية', 'Whole globe') : L(REG[k].ar, REG[k].en); }
function regionOptions(selected) {
  var out = [];
  Object.keys(REG).forEach(function (k) {
    out.push('<option value="' + k + '"' + (k === selected ? ' selected' : '') + '>' + esc(regionName(k)) + '</option>');
  });
  return out.join('');
}
function varOptions(selected) {
  return ['rsdt', 'rsut', 'rlut', 'net', 'albedo', 'cre_sw', 'cre_lw', 'cre_net'].map(function (v) {
    return '<option value="' + v + '"' + (v === selected ? ' selected' : '') + '>' + esc(varName(v)) + '</option>';
  }).join('');
}

/* ---------------- screen: overview ---------------- */
function renderOverview() {
  var netA = annualOf('globe', 'net'), albA = annualOf('globe', 'albedo');
  var xs = S.years.slice();
  var fit = linfit(xs.filter(function (y) { return S.full_years.indexOf(y) >= 0; }),
                   S.years.map(function (y, i) { return S.full_years.indexOf(y) >= 0 ? netA[i] : null; }));
  var trendLine = S.years.map(function (y) { return fit ? fit.intercept + fit.slope * y : null; });
  var netNow = mean(G.series.net), albNow = mean(G.series.albedo.filter(function (x) { return x !== null; }));
  var eg = REG.egypt, egNet = mean(eg.series.net);
  var h = '';
  h += '<div class="card"><h2>' + L('ماذا يقيس هذا التطبيق', 'What this app measures') + '</h2>' +
    '<p>' + L('هذا التطبيق يحلّل الإشعاع الشمسي الوارد والمنعكس والحرارة الصاعدة عند قمة الغلاف الجوي، شهريًا، على شبكة درجة واحدة، من مارس 2000 إلى سبتمبر 2025. كل رقم محسوب من ملفات CERES المنشورة، ولا يوجد رقم مقدّر أو مُكمَّل.',
      'This app analyses incoming and reflected sunlight and outgoing heat at the top of the atmosphere, monthly, on a one-degree grid, from March 2000 to September 2025. Every number is computed from published CERES files; none is estimated or filled.') + '</p>' +
    explain('الإشعاع عند قمة الغلاف الجوي هو أول ما تستقبله الأرض من الشمس وآخر ما تفقده إلى الفضاء. الفرق بينهما هو الطاقة التي تبقى في نظام المناخ. تخيّل ميزانية: الداخل راتب، والخارج مصروف، والباقي في الحساب هو ما يسخّن الكوكب.',
      'Top-of-atmosphere radiation is the first thing Earth receives from the Sun and the last thing it loses to space. The difference is the energy left inside the climate system. Think of a budget: income is sunlight, spending is outgoing radiation, and the leftover balance is what heats the planet.') +
    '</div>';

  h += '<div class="grid g4">' +
    kpi(L('صافي الإشعاع العالمي', 'Global net radiation'), fmt(netNow, 2), 'W m⁻²', L('متوسط 307 شهرًا', 'mean of 307 months'), 'fig-globe-net') +
    kpi(L('البياض الكوكبي', 'Planetary albedo'), fmt(albNow, 3), '', L('نسبة ضوء الشمس المنعكس', 'share of sunlight reflected'), 'fig-globe-albedo') +
    kpi(L('صافي مصر', 'Egypt net'), fmt(egNet, 2), 'W m⁻²', L('صندوق 22–31.7N × 24.7–36.9E', 'box 22–31.7N × 24.7–36.9E'), 'fig-egypt-net') +
    kpi(L('أشهر البيانات', 'Months of data'), fmt(MONTHS.length, 0), '', MONTHS[0] + ' → ' + MONTHS[MONTHS.length - 1], 'fig-months') +
    '</div>';

  h += '<div class="card"><h3>' + L('صافي التوازن السنوي وأثر الاتجاه', 'Annual net balance and the trend') + '</h3>' +
    svgLine({ series: [{ name: L('صافي سنوي', 'Annual net'), values: netA, color: '#1f6f8b' }, { name: L('خط الاتجاه 2001–2024', 'Trend line 2001–2024'), values: trendLine, color: '#b5651d', dash: true, width: 2 }],
      n: S.years.length, xTicks: S.years.map(function (y, i) { return { i: i, label: String(y) }; }).filter(function (t, i) { return i % 5 === 0; }),
      aria: 'annual net radiation' }) +
    explain('السنة الكاملة فقط (2001–2024) تدخل في الاتجاه؛ سنتا 2000 و2025 ناقصتان لأن السلسلة تبدأ في مارس وتنتهي في سبتمبر. القفزات بين سنة وأخرى طبيعية (نينيو، براكين، سحاب) وليست خطأ.',
      'Only complete years (2001–2024) enter the trend; 2000 and 2025 are partial because the record starts in March and ends in September. Year-to-year jumps are natural variability (El Niño, volcanoes, cloud), not error.') + '</div>';

  h += '<div class="card"><h3>' + L('خريطة صافي الإشعاع (مناخولوجيا 2000–2025)', 'Map of net radiation (2000–2025 climatology)') + '</h3>' +
    '<div class="hm">' + svgHeat(S.maps.net, S.maps.lat2, S.maps.lon2, { kind: 'net', unit: 'W m⁻²', aria: 'net radiation map' }) + '</div>' +
    explain('الأحمر يعني سطحًا يفقد طاقة أكثر مما يستقبل، والأخضر يعني اكتسابًا. الصحارى والقطبان حمراء، والمحيطات المدارية خضراء. هذا التباين هو الذي يحرّك الرياح التي تنقل الحرارة من المدارات إلى القطبين.',
      'Red means a surface losing more energy than it gains, green means gaining. Deserts and the poles are red; tropical oceans are green. That contrast drives the winds that carry heat from the tropics to the poles.') + '</div>';

  h += '<div class="card"><h3>' + L('مصر مقابل مراجع عالمية', 'Egypt against world references') + '</h3>' +
    '<div class="grid g2"><div>' + svgBars({ items: [
      { label: regionName('egypt'), value: egNet }, { label: regionName('sahara_core'), value: mean(REG.sahara_core.series.net) },
      { label: regionName('congo'), value: mean(REG.congo.series.net) }, { label: regionName('globe'), value: netNow }], nd: 1, height: 190, aria: 'Egypt vs references net' }) + '</div>' +
    '<div>' + svgBars({ items: [
      { label: regionName('egypt'), value: mean(eg.series.albedo.filter(function (x) { return x !== null; })) },
      { label: regionName('sahara_core'), value: mean(REG.sahara_core.series.albedo.filter(function (x) { return x !== null; })) },
      { label: regionName('antarctica'), value: mean(REG.antarctica.series.albedo.filter(function (x) { return x !== null; })) },
      { label: regionName('globe'), value: albNow }], nd: 3, height: 190, color: '#b5651d', aria: 'Egypt vs references albedo' }) + '</div></div>' +
    explain('مصر تفقد طاقة صافيًا مثل بقية الصحارى، وبياضها أعلى من المتوسط العالمي. المقارنة مع الكونغو تبين الفرق الذي يصنعه السحاب والماء، ومع القارة القطبية تبين الحد الأقصى للبياض.',
      'Egypt loses energy on balance like other deserts, and its albedo is above the global mean. The Congo comparison shows what cloud and water do; the Antarctic comparison shows the upper limit of brightness.') + '</div>';
  return h;
}
function kpi(label, val, unit, note, id) {
  return '<div class="kpi" id="' + id + '"><div class="lab">' + esc(label) + '</div><div class="val">' + esc(val) + (unit ? ' <small>' + esc(unit) + '</small>' : '') + '</div><div class="note">' + esc(note) + '</div></div>';
}

/* ---------------- screen: series ---------------- */
function renderSeries() {
  var k = state.series.region, v = state.series.vari;
  var s = seriesOf(k, v);
  var vals = s.filter(function (x) { return x !== null; });
  var annual = annualOf(k, v);
  var fit = linfit(S.full_years, S.full_years.map(function (y) { var i = S.years.indexOf(y); return annual[i]; }));
  var h = '<div class="card"><div class="filters">' +
    '<label>' + u('varSel') + '/<span class="small">' + u('varSel') + '</span> <select id="sel-var">' + varOptions(v) + '</select></label>' +
    '<label>' + u('regSel') + '/<span class="small">' + u('regSel') + '</span> <select id="sel-region">' + regionOptions(k) + '</select></label>' +
    '<span class="pill">' + esc(varName(v)) + ' · ' + MONTHS[0] + ' → ' + MONTHS[MONTHS.length - 1] + '</span></div>' +
    '<h3>' + esc(regionName(k)) + ' — ' + esc(varName(v)) + ' (' + esc(varUnit(v)) + ')</h3>' +
    svgLine({ series: [{ name: varName(v), values: s, color: '#1f6f8b' }], n: s.length, xTicks: xTicksForMonths(s.length), aria: 'monthly series' }) +
    '<div class="grid g4" style="margin-top:10px">' +
    kpi(u('mean'), fmt(mean(vals), 2), varUnit(v), MONTHS.length + ' ' + L('شهرًا', 'months'), 'st-mean') +
    kpi(u('min'), fmt(Math.min.apply(null, vals), 2), varUnit(v), '', 'st-min') +
    kpi(u('max'), fmt(Math.max.apply(null, vals), 2), varUnit(v), '', 'st-max') +
    kpi(u('trend'), fit ? fmt(fit.slope * 10, 3) : '—', varUnit(v) + '/10y', fit ? 'r² = ' + fmt(fit.r2, 3) : '', 'st-trend') +
    '</div>' +
    explain('الخط يعرض كل شهر على حدة بلا تجميع أو تنعيم، ولذلك يظهر التأرجح الموسمي الكبير. الاتجاه محسوب على المتوسطات السنوية للسنة الكاملة فقط، لا على الأشهر.',
      'The line shows every month with no aggregation or smoothing, which is why the seasonal swing dominates. The trend uses complete-year annual means, not monthly values.') + '</div>';
  h += '<div class="card"><h3>' + u('annual') + '</h3><div style="max-height:320px;overflow:auto"><table><thead><tr><th>' + u('year') + '</th><th class="num">' + u('value') + '</th></tr></thead><tbody>' +
    S.years.map(function (y, i) {
      var val = annual[i], partial = S.partial_years.indexOf(y) >= 0;
      return '<tr><td>' + y + (partial ? ' <span class="badge">' + L('ناقص', 'partial') + '</span>' : '') + '</td><td class="num">' + fmt(val, 2) + '</td></tr>';
    }).join('') + '</tbody></table></div></div>';
  return h;
}

/* ---------------- screen: comparison ---------------- */
function renderCompare() {
  var m = state.compare.metric;
  var rows = Object.keys(REG).map(function (k) {
    var v = mean(REG[k].series[m].filter(function (x) { return x !== null; }));
    return { key: k, value: v, cells: REG[k].cells, lat: REG[k].lat, lon: REG[k].lon };
  }).sort(function (a, b) { return b.value - a.value; });
  var items = rows.map(function (r) {
    var nm = regionName(r.key);
    if (nm.length > 26) nm = nm.slice(0, 25) + '…';
    return { label: nm, value: r.value, color: r.key === 'egypt' ? '#b5651d' : (r.value >= 0 ? '#2f7d4f' : '#a4342b') };
  });
  var h = '<div class="card"><div class="filters"><label>' + u('metricSel') + ' / <span class="small">' + u('metricSel') + '</span> <select id="sel-metric">' +
    ['net', 'albedo', 'rlut', 'rsdt', 'cre_net', 'abs_sw'].map(function (x) { return '<option value="' + x + '"' + (x === m ? ' selected' : '') + '>' + esc(varName(x)) + '</option>'; }).join('') +
    '</select></label><span class="pill">' + esc(varName(m)) + ' · ' + MONTHS[0] + ' → ' + MONTHS[MONTHS.length - 1] + '</span></div>' +
    '<h3>' + L('كل الصناديق مرتّبة تنازليًا', 'All boxes ranked high to low') + '</h3>' + svgBars({ items: items, nd: m === 'albedo' ? 3 : 1, labelWidth: 190, height: Math.max(320, items.length * 23), aria: 'region ranking' }) +
    explain('كل صندوق مستطيل بنفس طريقة الحساب (متوسط مرجّح بجيب تمام العرض). الصندوق الملوّن بالبرتقالي هو مصر. الفرق بين أي صندوقين يعود إلى البياض والرطوبة والسحاب، لا إلى قوة الشمس لأنها متقاربة على هذا النطاق.',
      'Every box is a rectangle computed the same way (cosine-weighted mean). Orange marks Egypt. Differences between boxes come from albedo, moisture and cloud, not solar strength, which varies little across this band.') + '</div>';
  h += '<div class="card"><h3>' + L('جدول الصناديق', 'Box table') + '</h3><div style="max-height:420px;overflow:auto"><table><thead><tr><th>' + u('box') + '</th><th>' + L('خط العرض', 'Latitude') + '</th><th>' + L('خط الطول', 'Longitude') + '</th><th class="num">' + u('cells') + '</th><th class="num">' + u('value') + '</th></tr></thead><tbody>' +
    rows.map(function (r) {
      return '<tr><td>' + esc(regionName(r.key)) + '</td><td class="num">' + fmt(r.lat[0], 1) + ' … ' + fmt(r.lat[1], 1) + '</td><td class="num">' + fmt(r.lon[0], 1) + ' … ' + fmt(r.lon[1], 1) + '</td><td class="num">' + r.cells + '</td><td class="num">' + fmt(r.value, m === 'albedo' ? 3 : 2) + '</td></tr>';
    }).join('') + '</tbody></table></div></div>';
  return h;
}

/* ---------------- screen: simulation ---------------- */
var R_EARTH = 6371000, A_EARTH = 5.10072e14, RHO = 1025, CP = 3990, SEC_YEAR = 3.15576e7;
function boxArea(lat0, lat1, lon0, lon1) {
  var d2r = Math.PI / 180;
  var dlon = ((lon1 - lon0 + 360) % 360) * d2r;
  return R_EARTH * R_EARTH * dlon * (Math.sin(lat1 * d2r) - Math.sin(lat0 * d2r));
}
function simBlock(id, titleAr, titleEn, inputsHtml, outHtml, explainAr, explainEn) {
  return '<div class="card sim" id="sim-' + id + '"><div><h3>' + L(titleAr, titleEn) + '</h3>' +
    '<div class="inputs">' + inputsHtml + '</div>' + explain(explainAr, explainEn) + '</div><div><div class="out" id="out-' + id + '">' + outHtml + '</div></div></div>';
}
function renderSim() {
  var h = '<div class="card"><h2>' + L('المحاكاة: ماذا لو تغيّر شيء؟', 'Simulation: what if something changed?') + '</h2><p>' +
    L('كل محاكاة تفصل المقيس عن المتوقع، وتطبع المعادلة بأرقامها، وتعطي حسابًا عكسيًا حين يكون للهدف معنى. المتوقع محسوب بمعادلة خطية من المقيس، وليس تنبؤًا بمسار المناخ.',
      'Each simulation separates measured from projected values, prints the formula with its numbers, and offers a reverse calculation where a target makes sense. Projected values come from a linear relation on measured data, not from a climate forecast.') + '</p></div>';

  /* 1. albedo -> net */
  h += simBlock('albedo', 'أثر تغيّر البياض على الصافي', 'The effect of an albedo change on net radiation',
    '<label>' + L('المنطقة', 'Region') + '</label><select id="sa-region">' + regionOptions('globe') + '</select>' +
    '<label>' + L('تغيّر البياض (نقاط مئوية)', 'Albedo change (percentage points)') + ' <b id="sa-val">+1.0</b></label><input type="range" id="sa-d" min="-5" max="5" step="0.1" value="1">' +
    '<label>' + L('هدف عكسي: تغيّر مطلوب في الصافي (W m⁻²)', 'Reverse target: wanted change in net (W m⁻²)') + ' <b id="sa-tgt-val">-1.0</b></label><input type="range" id="sa-tgt" min="-5" max="5" step="0.1" value="-1">',
    '<div id="sa-out"></div>',
    'البياض يحدد كم يُرفض من ضوء الشمس. زيادة نقطة مئوية واحدة في البياض تعني أن السطح يعكس 1% إضافية من الوارد، فينقص الصافي بمقدار 1% من الوارد. هذا خطّي تقريبًا لأن الوارد لا يتغيّر مع البياض.',
    'Albedo sets how much sunlight is rejected. One percentage point more albedo means the surface reflects 1% more of what arrives, so net falls by 1% of incoming. This is close to linear because incoming light does not depend on albedo.');

  /* 2. cloud removal */
  h += simBlock('cloud', 'لو أُزيل السحاب', 'If the clouds were removed',
    '<label>' + L('المنطقة', 'Region') + '</label><select id="sc-region">' + regionOptions('globe') + '</select>',
    '<div id="sc-out"></div>',
    'أثر السحاب = الفرق بين السماء الكاملة والصافية. إزالة السحاب تعني إزالة هذا الفرق فقط، مع بقاء الشمس والسطح كما هما. هذه تجربة فكرية لا سيناريو مناخي.',
    'The cloud effect is the difference between all-sky and clear-sky. Removing cloud removes only that difference while sun and surface stay the same. This is a thought experiment, not a climate scenario.');

  /* 3. ocean heat */
  h += simBlock('ocean', 'الطاقة الزائدة وحرارة المحيط', 'Excess energy and ocean heat',
    '<label>' + L('الاختلال (W m⁻²)', 'Imbalance (W m⁻²)') + ' <b id="so-e-val">' + fmt(mean(G.series.net), 2) + '</b></label><input type="range" id="so-e" min="0" max="3" step="0.05" value="' + mean(G.series.net).toFixed(2) + '">' +
    '<label>' + L('سُمك طبقة المحيط (متر)', 'Ocean layer depth (m)') + ' <b id="so-d-val">100</b></label><input type="range" id="so-d" min="50" max="700" step="10" value="100">' +
    '<label>' + L('عدد السنوات', 'Years') + ' <b id="so-y-val">10</b></label><input type="range" id="so-y" min="1" max="30" step="1" value="10">' +
    '<label>' + L('هدف عكسي: ارتفاع حرارة مطلوب (K)', 'Reverse target: wanted warming (K)') + ' <b id="so-t-val">0.10</b></label><input type="range" id="so-t" min="0.05" max="1" step="0.05" value="0.1">',
    '<div id="so-out"></div>',
    'الطاقة الزائدة لا تختفي: معظمها يدخل المحيط. الحساب يستخدم حرارة نوعية 3990 جول/كجم/كلفن وكثافة 1025 كجم/م³، ويوزّع الطاقة على طبقة محددة السماكة فقط، وهو تبسيط لأن الحرارة لا تتوزع بالتساوي.',
    'Excess energy does not vanish: most of it enters the ocean. The calculation uses a specific heat of 3990 J/kg/K and a density of 1025 kg/m³ and spreads the energy through a chosen layer only, a simplification because heat does not mix evenly.');

  /* 4. regional export */
  h += simBlock('export', 'تصدير الطاقة من منطقة', 'Energy exported by a region',
    '<label>' + L('المنطقة', 'Region') + '</label><select id="se-region">' + regionOptions('egypt') + '</select>',
    '<div id="se-out"></div>',
    'الصافي السالب يعني أن المنطقة تشعّ أكثر مما تمتص، والفرق يُصدَّر إلى الغلاف الجوي. تحويله إلى تيراواط يجعل الرقم ملموسًا: 1 W m⁻² على مساحة مصر يساوي عشرات التيراواط.',
    'A negative net means the region radiates more than it absorbs and exports the difference to the atmosphere. Converting to terawatts makes it tangible: 1 W m⁻² over Egypt is tens of terawatts.');

  /* 5. desert greening */
  h += simBlock('desert', 'لو انخفض بياض الصحراء', 'If desert albedo fell',
    '<label>' + L('المنطقة', 'Region') + '</label><select id="sd-region">' + regionOptions('sahara_core') + '</select>' +
    '<label>' + L('انخفاض البياض (نقاط مئوية)', 'Albedo decrease (percentage points)') + ' <b id="sd-val">2.0</b></label><input type="range" id="sd-d" min="0" max="10" step="0.1" value="2">',
    '<div id="sd-out"></div>',
    'تعمير الصحراء أو تغطيتها بألواح شمسية داكنة يخفض البياض ويزيد الامتصاص محليًا. الحساب يحوّل الزيادة المحلية إلى ما يعادلها على مستوى الكوكب بقسمة المساحات.',
    'Greening a desert or covering it with dark panels lowers albedo and raises local absorption. The calculation converts the local increase to a planet-wide equivalent by dividing the areas.');

  /* 6. cloud tuning */
  h += simBlock('tune', 'ضبط أثر السحاب', 'Tuning the cloud effect',
    '<label>' + L('تغيّر أثر السحاب على الموجات القصيرة (%)', 'Change in cloud shortwave effect (%)') + ' <b id="st-val">-5</b></label><input type="range" id="st-p" min="-20" max="20" step="1" value="-5">',
    '<div id="st-out"></div>',
    'أثر السحاب القصير سالب (تبريد). تعزيزه بنسبة معينة يبرّد الكوكب، وإضعافه يدفئه. الحساب خطّي في النسبة، ويقارن النتيجة بقوة مضاعفة ثاني أكسيد الكربون (3.7 W m⁻²) كمقياس مرجعي شائع.',
    'The shortwave cloud effect is negative (cooling). Strengthening it cools the planet; weakening it warms. The calculation is linear in the percentage and compares the result with the 3.7 W m⁻² often used for doubled CO₂.');

  return h;
}
function isolateNumbers(root) {
  if (!root || !document.createTreeWalker) return;
  var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
  var n;
  while ((n = walker.nextNode())) {
    if (/[0-9]/.test(n.nodeValue)) {
      n.nodeValue = n.nodeValue.replace(/(-?\d[\d,]*(?:\.\d+)?)/g, '\u2066$1\u2069');
    }
  }
}
function isolateAllSimOutputs() {
  Array.prototype.forEach.call(document.querySelectorAll('#screen-sim .out'), isolateNumbers);
}
function bindSims() {
  function on(id, ev, fn) { var el = document.getElementById(id); if (el) el.addEventListener(ev, function () { fn(); isolateAllSimOutputs(); }); }
  function upd(id, fn) { var el = document.getElementById(id); if (el) fn(el); }

  function albedo() {
    var k = document.getElementById('sa-region').value;
    var d = parseFloat(document.getElementById('sa-d').value);
    var rsdt = mean(seriesOf(k, 'rsdt')), net = mean(seriesOf(k, 'net'));
    var dnet = -rsdt * d / 100;
    document.getElementById('sa-val').textContent = (d >= 0 ? '+' : '') + fmt(d, 1);
    var tgt = parseFloat(document.getElementById('sa-tgt').value);
    document.getElementById('sa-tgt-val').textContent = fmt(tgt, 1);
    var need = -tgt / rsdt * 100;
    document.getElementById('sa-out').innerHTML =
      '<div class="big" id="sa-out-main">' + fmt(dnet, 2) + ' W m⁻² <span class="tag proj">' + u('projected') + '</span></div>' +
      '<div class="small">' + L('الصافي الجديد', 'New net') + ': ' + fmt(net + dnet, 2) + ' W m⁻² (' + L('المقيس', 'measured') + ' ' + fmt(net, 2) + ')</div>' +
      '<div class="rowlab">' + L('المعادلة', 'Formula') + '</div><div class="mono">Δnet = −rsdt × Δα = −' + fmt(rsdt, 2) + ' × ' + fmt(d / 100, 3) + ' = ' + fmt(dnet, 2) + ' W m⁻²</div>' +
      '<div class="rowlab">' + u('reverse') + '</div><div class="mono">Δα = −Δnet ÷ rsdt = −(' + fmt(tgt, 2) + ') ÷ ' + fmt(rsdt, 2) + ' = ' + fmt(need, 2) + ' %</div>';
  }
  ['sa-region', 'sa-d', 'sa-tgt'].forEach(function (id) { on(id, 'input', albedo); on(id, 'change', albedo); });

  function cloud() {
    var k = document.getElementById('sc-region').value;
    var net = mean(seriesOf(k, 'net')), cre = mean(seriesOf(k, 'cre_net'));
    var sw = mean(seriesOf(k, 'cre_sw')), lw = mean(seriesOf(k, 'cre_lw'));
    document.getElementById('sc-out').innerHTML =
      '<div class="big" id="sc-out-main">' + fmt(net - cre, 2) + ' W m⁻² <span class="tag proj">' + u('projected') + '</span></div>' +
      '<div class="small">' + L('المقيس', 'measured') + ': ' + fmt(net, 2) + ' W m⁻² · ' + L('أثر السحاب', 'cloud effect') + ' ' + fmt(cre, 2) + ' W m⁻²</div>' +
      '<div class="rowlab">' + L('المعادلة', 'Formula') + '</div><div class="mono">net(no cloud) = net − CRE = ' + fmt(net, 2) + ' − (' + fmt(cre, 2) + ') = ' + fmt(net - cre, 2) + ' W m⁻²</div>' +
      '<div class="small">CRE = CRE_SW + CRE_LW = ' + fmt(sw, 2) + ' + (' + fmt(lw, 2) + ')</div>' +
      '<div class="rowlab">' + u('reverse') + '</div><div class="mono">' + L('التغيّر المطلوب في CRE_SW لعكس 1 W m⁻² = ', 'CRE_SW change needed to offset 1 W m⁻² = ') + fmt(1 / Math.abs(sw) * 100, 1) + ' %</div>';
  }
  ['sc-region'].forEach(function (id) { on(id, 'change', cloud); });

  function ocean() {
    var e = parseFloat(document.getElementById('so-e').value);
    var d = parseFloat(document.getElementById('so-d').value);
    var y = parseFloat(document.getElementById('so-y').value);
    var t = parseFloat(document.getElementById('so-t').value);
    document.getElementById('so-e-val').textContent = fmt(e, 2);
    document.getElementById('so-d-val').textContent = fmt(d, 0);
    document.getElementById('so-y-val').textContent = fmt(y, 0);
    document.getElementById('so-t-val').textContent = fmt(t, 2);
    var q = e * A_EARTH * y * SEC_YEAR;
    var dT = q / (RHO * CP * A_EARTH * d);
    var yearsForT = (t * RHO * CP * A_EARTH * d) / (e * A_EARTH * SEC_YEAR);
    document.getElementById('so-out').innerHTML =
      '<div class="big" id="so-out-main">' + fmt(q / 1e21, 2) + ' ZJ <span class="tag proj">' + u('projected') + '</span></div>' +
      '<div class="small">' + L('الطاقة المتراكمة في', 'Energy accumulated in') + ' ' + fmt(y, 0) + ' ' + L('سنة', 'years') + '</div>' +
      '<div class="small">' + L('ارتفاع حرارة الطبقة', 'Warming of the layer') + ': <b>' + fmt(dT, 3) + ' K</b> (' + fmt(d, 0) + ' m)</div>' +
      '<div class="rowlab">' + L('المعادلة', 'Formula') + '</div><div class="mono">Q = EEI × A × t = ' + fmt(e, 2) + ' × 5.10e14 × ' + fmt(y, 0) + '×3.156e7 = ' + fmt(q, 2) + ' J\nΔT = Q ÷ (ρ·c·A·h) = ' + fmt(dT, 3) + ' K</div>' +
      '<div class="rowlab">' + u('reverse') + '</div><div class="mono">t = ΔT·ρ·c·h ÷ EEI = ' + fmt(yearsForT, 1) + ' ' + L('سنة لارتفاع', 'years for') + ' ' + fmt(t, 2) + ' K</div>';
  }
  ['so-e', 'so-d', 'so-y', 'so-t'].forEach(function (id) { on(id, 'input', ocean); on(id, 'change', ocean); });

  function expo() {
    var k = document.getElementById('se-region').value;
    var r = REG[k];
    var area = boxArea(r.lat[0], r.lat[1], r.lon[0], r.lon[1]);
    var net = mean(r.series.net);
    var tw = net * area / 1e12;
    var globalExcess = mean(G.series.net) * A_EARTH / 1e12;
    document.getElementById('se-out').innerHTML =
      '<div class="big" id="se-out-main">' + fmt(tw, 1) + ' TW <span class="tag meas">' + u('measured') + '</span></div>' +
      '<div class="small">' + L('الطاقة الصافية المتبادلة مع الغلاف الجوي', 'Net energy exchanged with the atmosphere') + '</div>' +
      '<div class="small">' + L('مساحة الصندوق', 'Box area') + ': ' + fmt(area / 1e12, 2) + ' ' + L('مليون كم²', 'million km²') + '</div>' +
      '<div class="rowlab">' + L('المعادلة', 'Formula') + '</div><div class="mono">P = net × A = ' + fmt(net, 2) + ' W m⁻² × ' + fmt(area, 3) + ' m² = ' + fmt(tw, 1) + ' TW</div>' +
      '<div class="rowlab">' + u('reverse') + '</div><div class="mono">' + L('عدد صناديق مثل هذه يعادل الفائض العالمي', 'Boxes of this size equal to the global excess') + ' = ' + fmt(globalExcess / Math.abs(tw), 2) + '</div>';
  }
  ['se-region'].forEach(function (id) { on(id, 'change', expo); });

  function desert() {
    var k = document.getElementById('sd-region').value;
    var r = REG[k];
    var d = parseFloat(document.getElementById('sd-d').value);
    document.getElementById('sd-val').textContent = fmt(d, 1);
    var area = boxArea(r.lat[0], r.lat[1], r.lon[0], r.lon[1]);
    var rsdt = mean(r.series.rsdt);
    var dAbs = rsdt * d / 100;
    var dGlobal = dAbs * area / A_EARTH;
    var needed = 1 / (rsdt * area / A_EARTH) * 1; /* percentage points for 1 W m-2 global */
    document.getElementById('sd-out').innerHTML =
      '<div class="big" id="sd-out-main">' + fmt(dAbs, 2) + ' W m⁻² <span class="tag proj">' + u('projected') + '</span></div>' +
      '<div class="small">' + L('زيادة الامتصاص داخل الصندوق', 'Extra absorption inside the box') + '</div>' +
      '<div class="small">' + L('ما يعادلها عالميًا', 'Global equivalent') + ': <b>' + fmt(dGlobal, 3) + ' W m⁻²</b></div>' +
      '<div class="rowlab">' + L('المعادلة', 'Formula') + '</div><div class="mono">Δabs = rsdt × Δα = ' + fmt(rsdt, 2) + ' × ' + fmt(d / 100, 3) + ' = ' + fmt(dAbs, 2) + ' W m⁻²\nΔglobal = Δabs × A_box ÷ A_earth = ' + fmt(dGlobal, 3) + ' W m⁻²</div>' +
      '<div class="rowlab">' + u('reverse') + '</div><div class="mono">Δα = 1 ÷ (rsdt × A_box ÷ A_earth) = ' + fmt(needed, 2) + ' % ' + L('لكل 1 W m⁻² عالمي', 'per 1 W m⁻² global') + '</div>';
  }
  ['sd-region', 'sd-d'].forEach(function (id) { on(id, 'input', desert); on(id, 'change', desert); });

  function tune() {
    var p = parseFloat(document.getElementById('st-p').value);
    document.getElementById('st-val').textContent = fmt(p, 0);
    var sw = mean(G.series.cre_sw);
    var dnet = -sw * p / 100;
    var need = 3.7 / Math.abs(sw) * 100;
    document.getElementById('st-out').innerHTML =
      '<div class="big" id="st-out-main">' + fmt(dnet, 2) + ' W m⁻² <span class="tag proj">' + u('projected') + '</span></div>' +
      '<div class="small">' + L('المقيس: أثر السحاب القصير', 'Measured: shortwave cloud effect') + ' ' + fmt(sw, 2) + ' W m⁻²</div>' +
      '<div class="small">' + L('النتيجة كنسبة من قوة مضاعفة CO₂ (3.7)', 'Result as a share of doubled-CO₂ forcing (3.7)') + ': ' + fmt(100 * dnet / 3.7, 1) + '%</div>' +
      '<div class="rowlab">' + L('المعادلة', 'Formula') + '</div><div class="mono">Δnet = −CRE_SW × p = −(' + fmt(sw, 2) + ') × ' + fmt(p / 100, 3) + ' = ' + fmt(dnet, 2) + ' W m⁻²</div>' +
      '<div class="rowlab">' + u('reverse') + '</div><div class="mono">p = 3.7 ÷ |CRE_SW| = ' + fmt(need, 1) + ' % ' + L('لتعديل 3.7 W m⁻²', 'to offset 3.7 W m⁻²') + '</div>';
  }
  ['st-p'].forEach(function (id) { on(id, 'input', tune); on(id, 'change', tune); });

  albedo(); cloud(); ocean(); expo(); desert(); tune(); isolateAllSimOutputs();
}

/* ---------------- screen: numbered analyses ---------------- */
function renderAnalyses() {
  var secs = A.sections;
  var q = state.analysis.q.toLowerCase();
  var list = A.items.filter(function (it) {
    if (state.analysis.section !== 'all' && it.section !== state.analysis.section) return false;
    if (!q) return true;
    return (it.title.en + ' ' + it.title.ar + ' ' + it.conclusion.en + ' ' + it.conclusion.ar + ' ' + it.formula.en + ' ' + it.formula.ar).toLowerCase().indexOf(q) >= 0;
  });
  var h = '<div class="card"><h2>' + L('التحليلات المرقّمة', 'Numbered analyses') + '</h2><p>' + L('كل تحليل يعطي أرقامه المحسوبة، ومعادلته بأرقام حقيقية، والافتراض الذي يقوم عليه، وخلاصة مستخرجة من البيانات نفسها. الرقم في عنوان كل تحليل هو رقمه الثابت.',
    'Every analysis gives its computed figures, its formula with real numbers, the assumption it rests on, and a conclusion drawn from the data. The number in the header is its fixed identifier.') + '</p>' +
    '<div class="filters"><label>' + u('section') + ' <select id="sel-section"><option value="all"' + (state.analysis.section === 'all' ? ' selected' : '') + '>' + u('all') + '</option>' +
    Object.keys(secs).map(function (k) { return '<option value="' + k + '"' + (state.analysis.section === k ? ' selected' : '') + '>' + k + ' — ' + esc(L(secs[k].ar, secs[k].en)) + '</option>'; }).join('') +
    '</select></label><label>' + u('search') + ' <input id="inp-search" type="search" value="' + esc(state.analysis.q) + '" placeholder="' + L('مثال: البياض', 'e.g. albedo') + '"></label>' +
    '<span class="pill">' + u('count') + ': <b id="an-count">' + list.length + '</b> / ' + A.count + '</span></div></div>';

  list.forEach(function (it) {
    var figs = it.figures.map(function (fg, i) {
      return '<div class="figbox"><div class="l">' + esc(L(fg.label.ar, fg.label.en)) + '</div><div class="v" id="fig-' + it.id + '-' + i + '">' + esc(fg.value) + '<span>' + esc(fg.unit) + '</span></div></div>';
    }).join('');
    var sp = it.spark ? spark(seriesOf(it.spark.region, it.spark.var)) : '';
    h += '<div class="analysis" id="an-' + it.id + '"><h3><span class="id">' + it.id + '</span><span>' + esc(L(it.title.ar, it.title.en)) + '</span><span class="pill">' + it.section + '</span></h3>' +
      '<div class="rowlab">' + u('fig') + '</div><div class="figs">' + figs + '</div>' + sp +
      '<div class="rowlab">' + u('formula') + '</div><div class="mono">' + esc(L(it.formula.ar, it.formula.en)) + '</div>' +
      '<div class="rowlab">' + u('assumption') + '</div><p class="small">' + esc(L(it.assumption.ar, it.assumption.en)) + '</p>' +
      '<div class="rowlab">' + u('conclusion') + '</div><p>' + esc(L(it.conclusion.ar, it.conclusion.en)) + '</p></div>';
  });
  return h;
}

/* ---------------- screen: sources and method ---------------- */
var FILES = [
  ['rsdt', 'rsdt_mon_CERES-EBAF-4-2-1_NASA-GISS_gn_200003-202509.nc', 'https://g-eba899.6b7bd8.0ec8.data.globus.org/user_pub_work/obs4MIPs/NASA-LaRC/CERES-EBAF-4-2-1/mon/rsdt/gn/v20260220/rsdt_mon_CERES-EBAF-4-2-1_NASA-GISS_gn_200003-202509.nc'],
  ['rsut', 'rsut_mon_CERES-EBAF-4-2-1_NASA-GISS_gn_200003-202509.nc', 'https://g-eba899.6b7bd8.0ec8.data.globus.org/user_pub_work/obs4MIPs/NASA-LaRC/CERES-EBAF-4-2-1/mon/rsut/gn/v20260220/rsut_mon_CERES-EBAF-4-2-1_NASA-GISS_gn_200003-202509.nc'],
  ['rlut', 'rlut_mon_CERES-EBAF-4-2-1_NASA-GISS_gn_200003-202509.nc', 'https://g-eba899.6b7bd8.0ec8.data.globus.org/user_pub_work/obs4MIPs/NASA-LaRC/CERES-EBAF-4-2-1/mon/rlut/gn/v20260220/rlut_mon_CERES-EBAF-4-2-1_NASA-GISS_gn_200003-202509.nc'],
  ['rsutcs', 'rsutcs_mon_CERES-EBAF-4-2-1_NASA-GISS_gn_200003-202509.nc', 'https://g-eba899.6b7bd8.0ec8.data.globus.org/user_pub_work/obs4MIPs/NASA-LaRC/CERES-EBAF-4-2-1/mon/rsutcs/gn/v20260220/rsutcs_mon_CERES-EBAF-4-2-1_NASA-GISS_gn_200003-202509.nc'],
  ['rlutcs', 'rlutcs_mon_CERES-EBAF-4-2-1_NASA-GISS_gn_200003-202509.nc', 'https://g-eba899.6b7bd8.0ec8.data.globus.org/user_pub_work/obs4MIPs/NASA-LaRC/CERES-EBAF-4-2-1/mon/rlutcs/gn/v20260220/rlutcs_mon_CERES-EBAF-4-2-1_NASA-GISS_gn_200003-202509.nc'],
  ['rstcre', 'rstcre_mon_CERES-EBAF-4-2-1_NASA-GISS_gn_200003-202509.nc', 'https://g-eba899.6b7bd8.0ec8.data.globus.org/user_pub_work/obs4MIPs/NASA-LaRC/CERES-EBAF-4-2-1/mon/rstcre/gn/v20260220/rstcre_mon_CERES-EBAF-4-2-1_NASA-GISS_gn_200003-202509.nc'],
  ['rltcre', 'rltcre_mon_CERES-EBAF-4-2-1_NASA-GISS_gn_200003-202509.nc', 'https://g-eba899.6b7bd8.0ec8.data.globus.org/user_pub_work/obs4MIPs/NASA-LaRC/CERES-EBAF-4-2-1/mon/rltcre/gn/v20260220/rltcre_mon_CERES-EBAF-4-2-1_NASA-GISS_gn_200003-202509.nc']
];
function renderSources() {
  var h = '<div class="card"><h2>' + L('المصادر والمنهج', 'Sources and method') + '</h2>' +
    '<p>' + L('المنتج المستخدم: ', 'Product used: ') + '<b>' + esc(META.product) + '</b></p>' +
    '<p>' + L('الجهة: ', 'Institution: ') + esc(META.institution) + '</p>' +
    '<p>' + L('المعرّف الرقمي DOI: ', 'DOI: ') + '<span class="mono" style="display:inline-block;padding:2px 6px">' + esc(META.doi) + '</span></p>' +
    '<p>' + L('تاريخ التنزيل: ', 'Download date: ') + esc(META.download_date) + ' · ' + L('الإصدار: ', 'Version: ') + esc(META.version) + '</p>' +
    '<div class="rowlab">' + L('الترخيص (نصه الأصلي)', 'Licence (verbatim)') + '</div><div class="mono">' + esc(META.license) + '</div>' +
    '<p class="small">' + esc(META.license_note) + '</p>' +
    explain('الترخيص CC BY 4.0 يسمح بالاستخدام التجاري بشرط الإسناد. الإسناد المطلوب هو الإشارة إلى NASA-LaRC ومنتج CERES EBAF-TOA والـ DOI أعلاه. لا يوجد شرط يمنع الاستخدام التجاري، ولا يجوز الإيحاء بأن ناسا تُصدّق على هذا التطبيق.',
      'CC BY 4.0 allows commercial use with attribution. The required attribution names NASA-LaRC, the CERES EBAF-TOA product and the DOI above. Nothing forbids commercial use, and nothing may suggest that NASA endorses this app.') +
    '</div>';

  h += '<div class="card"><h3>' + L('الملف المصدر الذي استُخدم فعليًا', 'The source files actually used') + '</h3>' +
    '<p class="small">' + L('سبعة ملفات NetCDF شهريًا، نُزّلت من بوابة obs4MIPs على ESGF. حجمها الإجمالي نحو 224 ميجابايت. الأسماء كما هي على الخادم.',
      'Seven monthly NetCDF files downloaded from the obs4MIPs ESGF portal, about 224 MB in total. Names are exactly as served.') + '</p>' +
    '<div style="overflow:auto"><table><thead><tr><th>' + L('المتغيّر', 'Variable') + '</th><th>' + L('الملف', 'File') + '</th></tr></thead><tbody>' +
    FILES.map(function (x) { return '<tr><td>' + x[0] + '</td><td class="mono" style="font-size:11px">' + esc(x[1]) + '</td></tr>'; }).join('') +
    '</tbody></table></div>' +
    '<div class="rowlab">' + L('مسار التنزيل الكامل (مثال: rsdt)', 'Full download path (rsdt example)') + '</div><div class="mono">' + esc(FILES[0][2]) + '</div></div>';

  h += '<div class="card"><h3>' + L('لماذا ليس منتج ES-9 المذكور في صفحة البيانات؟', 'Why not the ES-9 product named on the dataset page?') + '</h3>' +
    '<p>' + L('الصفحة المطلوبة (data.nasa.gov) هي منتج ES-9 «متوسطات إقليمية شهرية شبيهة بـ ERBE». ملفاته محفوظة في حاوية محمية في مركز ASDC ولا تُنزَّل إلا بحساب Earthdata Login. في 26 ديسمبر 2026 كان نموذج إنشاء الحساب معطلًا من جهة ناسا: أداة reCAPTCHA تُرجع «Invalid key type»، وكل محاولة تسجيل تنتهي برسالة «reCAPTCHA verification failed». جُرّب التسجيل آليًا وفي متصفح حقيقي، ولم يُنشأ حساب.',
      'The requested page (data.nasa.gov) is the ES-9 product, "ERBE-like monthly regional averages". Its files live in a protected ASDC bucket and download only with an Earthdata Login account. On 26 December 2026 NASA\'s own signup form was broken: the reCAPTCHA widget returns "Invalid key type", and every submission ends with "reCAPTCHA verification failed". Scripted and real-browser signup were both attempted; no account was created.') + '</p>' +
    '<p>' + L('لذلك استُخدم منتج CERES آخر من العائلة نفسها ومتاح بترخيص مفتوح وقابل للتحقق: EBAF-TOA الإصدار 4.2.1 عبر obs4MIPs. الفرق: ES-9 يعطي متوسطات إقليمية 2.5° لكل ساعة ولكل يوم ولكل شهر، بينما EBAF-TOA يعطي متوسطات شهرية على شبكة 1°. كل الأرقام في هذا التطبيق من EBAF-TOA، وليست من ES-9.',
      'So another CERES product from the same family, openly licensed and verifiable, was used: EBAF-TOA Edition 4.2.1 through obs4MIPs. The difference: ES-9 gives 2.5° regional means per hour, day and month, while EBAF-TOA gives monthly means on a 1° grid. Every number in this app comes from EBAF-TOA, not from ES-9.') + '</p></div>';

  h += '<div class="card"><h3>' + L('الشبكة والترجيح والفترات', 'Grid, weighting and periods') + '</h3>' +
    '<ul class="small"><li>' + L('الشبكة: ', 'Grid: ') + esc(META.grid) + '</li>' +
    '<li>' + L('الترجيح: ', 'Weighting: ') + esc(META.weighting) + '</li>' +
    '<li>' + L('الفترة: ', 'Period: ') + MONTHS[0] + ' → ' + MONTHS[MONTHS.length - 1] + ' (' + MONTHS.length + ' ' + L('شهرًا', 'months') + ')</li>' +
    '<li>' + L('سنوات كاملة في الانحدار: ', 'Complete years in regressions: ') + S.full_years[0] + '–' + S.full_years[S.full_years.length - 1] + ' (' + S.full_years.length + ')</li>' +
    '<li>' + L('سنوات ناقصة مستبعدة من الاتجاه: ', 'Partial years excluded from trends: ') + S.partial_years.join(', ') + '</li>' +
    '<li>' + L('البياض: rsut ÷ rsdt، ويُستبعد الشهر إذا كان rsdt أقل من 20 W m⁻² (الليل القطبي) ويُذكر أنه مستبعد.', 'Albedo: rsut ÷ rsdt, and a month is excluded when rsdt is below 20 W m⁻² (polar night), which is stated wherever it applies.') + '</li>' +
    '<li>' + L('لا يوجد أي استكمال أو تقدير للقيم الناقصة: البيانات كاملة في هذه الملفات، وأي فراغ كان سيُترك فراغًا مسمّى.', 'No gap is filled or estimated: these files are complete, and any gap would have been left as a named gap.') + '</li></ul></div>';

  h += '<div class="card"><h3>' + L('تعريف كل صندوق إقليمي بالدرجات', 'Every regional box, defined in degrees') + '</h3>' +
    '<p class="small">' + L('كل صندوق مستطيل بحدود خطوط عرض وخطوط طول، ويشمل كل خلية يقع مركزها داخله. صندوق مصر: 22.0–31.7 شمالًا و24.7–36.9 شرقًا. لم يُطبَّق قناع بر/بحر لأن المنتج لا يحمل قناعًا، فالصندوق قد يضم جزءًا من البحر المتوسط أو الأحمر عند حدوده.',
      'Every box is a latitude-longitude rectangle that includes each cell whose centre falls inside it. Egypt: 22.0–31.7N, 24.7–36.9E. No land/sea mask was applied because the product carries none, so a box may include part of the Mediterranean or the Red Sea at its edges.') + '</p>' +
    '<div style="max-height:420px;overflow:auto"><table><thead><tr><th>' + L('الصندوق', 'Box') + '</th><th>' + L('النوع', 'Type') + '</th><th class="num">' + L('خط العرض', 'Latitude') + '</th><th class="num">' + L('خط الطول', 'Longitude') + '</th><th class="num">' + u('cells') + '</th><th class="num">' + L('أشهر بياض صالحة', 'Valid albedo months') + '</th></tr></thead><tbody>' +
    Object.keys(REG).map(function (k) {
      var r = REG[k];
      return '<tr><td>' + esc(regionName(k)) + '</td><td>' + esc(r.kind) + '</td><td class="num">' + fmt(r.lat[0], 1) + ' … ' + fmt(r.lat[1], 1) + '</td><td class="num">' + fmt(r.lon[0], 1) + ' … ' + fmt(r.lon[1], 1) + '</td><td class="num">' + r.cells + '</td><td class="num">' + r.sunlit_months + '</td></tr>';
    }).join('') + '</tbody></table></div></div>';

  h += '<div class="card"><h3>' + L('حدود يجب معرفتها', 'Limitations you should know') + '</h3><ul class="small">' +
    '<li>' + L('EBAF منتج «موزون» (Energy Balanced): الصافي العالمي مضبوط ليتوافق مع المحتوى الحراري للمحيط، لذا لا يجوز استخدامه لاستنتاج الاختلال من الصفر.', 'EBAF is an energy-balanced product: the global net is adjusted to match ocean heat content, so it cannot be used to derive the imbalance from scratch.') + '</li>' +
    '<li>' + L('الصناديق مستطيلة وتخلط البر بالبحر عند الحواف؛ دول مثل مصر وليبيا تحتوي بحرًا ضئيلًا، وجزر مثل قبرص تحتوي بحرًا كثيرًا.', 'Boxes are rectangles that mix land and sea at their edges; countries such as Egypt and Libya contain little sea, while islands such as Cyprus contain a lot.') + '</li>' +
    '<li>' + L('الصناديق الصغيرة (أقل من 20 خلية) حساسة لخلية واحدة، وعدد الخلايا مذكور في الجدول أعلاه.', 'Small boxes (under 20 cells) are sensitive to a single cell; the count is listed in the table above.') + '</li>' +
    '<li>' + L('البياض في المناطق القطبية محسوب من الأشهر المضاءة فقط، فلا يُقارن مباشرة بمناطق أخرى.', 'Polar albedo uses sunlit months only, so it is not directly comparable with other regions.') + '</li>' +
    '<li>' + L('دقة الشبكة درجة واحدة؛ ظواهر أصغر من 100 كم (مدن، جبال منفردة) لا تظهر.', 'The grid is one degree; features smaller than about 100 km (cities, single mountains) do not appear.') + '</li>' +
    '<li>' + L('هذا التطبيق يعمل بلا إنترنت: البيانات مدمجة كملخص موثّق، وملفات NetCDF الأصلية تُنزَّل من المسار المذكور أعلاه.', 'This app runs offline: the data are embedded as a documented summary, and the original NetCDF files are downloadable from the path above.') + '</li>' +
    '</ul></div>';
  return h;
}

/* ---------------- verification card ---------------- */
var VERIFY = (function () { var el = document.getElementById('verify-data'); if (!el) return null; try { return JSON.parse(el.textContent); } catch (e) { return null; } })();
function verifyCard() {
  if (!VERIFY) return '';
  var rows = VERIFY.checks.map(function (c) {
    return '<tr><td class="num">' + c.n + '</td><td>' + esc(c.key) + '</td><td class="num">' + esc(String(c.expected)) + '</td><td class="num">' + esc(String(c.rendered)) + '</td><td>' + (c.pass ? '<span class="pill ok">' + L('مطابق', 'match') + '</span>' : '<span class="pill warn">' + L('مختلف', 'differs') + '</span>') + '</td></tr>';
  }).join('');
  return '<div class="card" id="verify-card"><h3>' + L('التحقق قبل التسليم', 'Verification before delivery') + '</h3>' +
    '<p class="small">' + L('سكربت مستقل يقرأ ملفات NetCDF مباشرة بكود منفصل عن كود بناء الملخص، ويعيد حساب ', 'An independent script reads the NetCDF files with code separate from the snapshot builder and recomputes ') + VERIFY.total + L(' رقمًا، ثم يقارنها بما يطبعه هذا التطبيق في متصفح حقيقي.', ' figures, then compares them with what this app prints in a real browser.') + '</p>' +
    '<p><span class="pill ' + (VERIFY.all_pass ? 'ok' : 'warn') + '">' + (VERIFY.all_pass ? L('كل الأرقام مطابقة', 'all figures match') : L('يوجد اختلاف', 'a difference exists')) + '</span> ' +
    '<span class="pill">' + L('اختبار ذاتي', 'self-test') + ': ' + VERIFY.self_test.steps + ' ' + L('خطوة', 'steps') + ', ' + VERIFY.self_test.errors.length + ' ' + L('خطأ', 'errors') + '</span></p>' +
    '<div style="max-height:320px;overflow:auto"><table><thead><tr><th class="num">#</th><th>' + L('المفتاح', 'Key') + '</th><th class="num">' + L('من الملفات', 'From the files') + '</th><th class="num">' + L('من الصفحة', 'From the page') + '</th><th></th></tr></thead><tbody>' + rows + '</tbody></table></div></div>';
}

/* ---------------- shell ---------------- */
function buildTabs() {
  var nav = document.getElementById('tabs');
  nav.innerHTML = UI.tabs.map(function (t) {
    return '<button role="tab" id="tab-' + t[0] + '" data-screen="' + t[0] + '" aria-selected="' + (state.screen === t[0]) + '">' + esc(L(t[1], t[2])) + '</button>';
  }).join('');
  Array.prototype.slice.call(nav.querySelectorAll('button')).forEach(function (b) {
    b.addEventListener('click', function () { showScreen(b.getAttribute('data-screen')); });
  });
}
function showScreen(name) {
  state.screen = name;
  Array.prototype.slice.call(document.querySelectorAll('.screen')).forEach(function (s) {
    s.classList.toggle('active', s.id === 'screen-' + name);
  });
  Array.prototype.slice.call(document.querySelectorAll('#tabs button')).forEach(function (b) {
    b.setAttribute('aria-selected', String(b.getAttribute('data-screen') === name));
  });
  renderScreen(name);
  if (location.hash !== '#' + name) { try { history.replaceState(null, '', '#' + name); } catch (e) {} }
}
function renderScreen(name) {
  var el = document.getElementById('screen-' + name);
  if (!el) return;
  if (name === 'overview') el.innerHTML = renderOverview();
  else if (name === 'series') { el.innerHTML = renderSeries(); bindSeries(); }
  else if (name === 'compare') { el.innerHTML = renderCompare(); bindCompare(); }
  else if (name === 'sim') { el.innerHTML = renderSim(); bindSims(); }
  else if (name === 'analyses') { el.innerHTML = renderAnalyses(); bindAnalyses(); }
  else if (name === 'sources') { el.innerHTML = renderSources() + verifyCard(); }
}
function bindSeries() {
  var v = document.getElementById('sel-var'), r = document.getElementById('sel-region');
  if (v) v.addEventListener('change', function () { state.series.vari = v.value; renderScreen('series'); });
  if (r) r.addEventListener('change', function () { state.series.region = r.value; renderScreen('series'); });
}
function bindCompare() {
  var m = document.getElementById('sel-metric');
  if (m) m.addEventListener('change', function () { state.compare.metric = m.value; renderScreen('compare'); });
}
function bindAnalyses() {
  var s = document.getElementById('sel-section');
  if (s) s.addEventListener('change', function () { state.analysis.section = s.value; renderScreen('analyses'); });
  var q = document.getElementById('inp-search');
  if (q) q.addEventListener('input', function () {
    state.analysis.q = q.value;
    var pos = q.selectionStart;
    renderScreen('analyses');
    var nq = document.getElementById('inp-search');
    if (nq) { nq.focus(); try { nq.setSelectionRange(pos, pos); } catch (e) {} }
  });
}
function setLang(lang) {
  state.lang = lang;
  document.documentElement.lang = lang;
  document.documentElement.dir = (lang === 'ar') ? 'rtl' : 'ltr';
  document.getElementById('app-title').textContent = L('توازن الإشعاع الأرضي (ناسا)', 'Earth\'s radiation balance (NASA)');
  document.getElementById('app-sub').textContent = L('إشعاع CERES عند قمة الغلاف الجوي · مارس 2000 – سبتمبر 2025', 'CERES top-of-atmosphere radiation · March 2000 – September 2025');
  document.getElementById('lbl-lang').textContent = L('اللغة', 'Language');
  document.getElementById('lbl-default').textContent = L('اللغة الافتراضية', 'Default language');
  var ls = document.getElementById('lang-select'); if (ls) ls.value = lang;
  var ds = document.getElementById('default-lang'); if (ds) ds.value = localStorage.getItem('ceres.defaultLang') || 'ar';
  document.getElementById('foot').innerHTML = L(
    'كل الأرقام محسوبة من ملفات CERES EBAF-TOA 4.2.1 المنشورة. لا يعمل التطبيق بأي اتصال بالشبكة. الترخيص CC BY 4.0 مع الإسناد إلى NASA-LaRC.',
    'All figures are computed from the published CERES EBAF-TOA 4.2.1 files. The app makes no network calls. Licence CC BY 4.0 with attribution to NASA-LaRC.');
  buildTabs();
  Array.prototype.slice.call(document.querySelectorAll('.screen')).forEach(function (s) { if (s.classList.contains('active')) renderScreen(s.id.replace('screen-', '')); });
}
function init() {
  var ls = document.getElementById('lang-select');
  var ds = document.getElementById('default-lang');
  ds.value = localStorage.getItem('ceres.defaultLang') || 'ar';
  ls.addEventListener('change', function () { setLang(ls.value); });
  ds.addEventListener('change', function () {
    localStorage.setItem('ceres.defaultLang', ds.value);
    setLang(ds.value);
  });
  var h = (location.hash || '').replace('#', '');
  if (['overview', 'series', 'compare', 'sim', 'analyses', 'sources'].indexOf(h) >= 0) state.screen = h;
  setLang(state.lang);
  showScreen(state.screen);
}

/* ---------------- self test ---------------- */
window.__selfTest = function () {
  var startErr = ERRORS.length, steps = 0, problems = [];
  var names = ['overview', 'series', 'compare', 'sim', 'analyses', 'sources'];
  ['ar', 'en'].forEach(function (lang) {
    setLang(lang); steps++;
    names.forEach(function (name) {
      showScreen(name); steps++;
      var scr = document.getElementById('screen-' + name);
      if (!scr || scr.innerHTML.length < 500) problems.push('empty:' + name + ':' + lang);
      var ids = Array.prototype.map.call(scr.querySelectorAll('select'), function (s) { return s.id; });
      ids.forEach(function (id) {
        var sel = document.getElementById(id);
        if (!sel) return;
        var vals = Array.prototype.map.call(sel.options, function (o) { return o.value; });
        vals.forEach(function (v) {
          var cur = document.getElementById(id);
          if (!cur) return;
          cur.value = v;
          cur.dispatchEvent(new Event('change', { bubbles: true }));
          steps++;
        });
      });
      var ranges = Array.prototype.map.call(document.querySelectorAll('#screen-sim input[type=range]'), function (r) { return r.id; });
      ranges.forEach(function (id) {
        var el = document.getElementById(id);
        if (!el) return;
        [el.min, String((parseFloat(el.min) + parseFloat(el.max)) / 2), el.max].forEach(function (v) {
          var cur = document.getElementById(id);
          if (!cur) return;
          cur.value = v;
          cur.dispatchEvent(new Event('input', { bubbles: true }));
          steps++;
        });
      });
      Array.prototype.slice.call(document.querySelectorAll('#screen-' + name + ' details')).forEach(function (d) { d.open = true; steps++; });
      var charts = scr.querySelectorAll('svg.chart').length;
      if ((name === 'overview' || name === 'series' || name === 'compare') && charts === 0) problems.push('no-chart:' + name + ':' + lang);
    });
    showScreen('analyses'); steps++;
    var secSel = document.getElementById('sel-section');
    if (secSel) { secSel.value = 'all'; secSel.dispatchEvent(new Event('change', { bubbles: true })); }
    var srch = document.getElementById('inp-search');
    if (srch && srch.value) { srch.value = ''; srch.dispatchEvent(new Event('input', { bubbles: true })); }
    steps += 2;
    A.items.forEach(function (it) {
      var el = document.getElementById('an-' + it.id);
      if (!el) problems.push('missing-analysis:' + it.id + ':' + lang);
      else if (el.textContent.length < 120) problems.push('thin-analysis:' + it.id + ':' + lang);
      steps++;
    });
  });
  setLang('ar'); showScreen('overview');
  return { steps: steps, errors: ERRORS.slice(startErr), problems: problems, analyses: A.items.length };
};

if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
