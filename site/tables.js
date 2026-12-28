'use strict';

// phase2/venus.py, as verified by verify_phase2.py. For cycles i = 122…247,
// each value is the modeled morning JDN minus (1364360 + 584283 + 584*i).
const dawn = {
  0: [9,8,12,10,9,9,8,11,10,9,8,7,11,9,8,8,7,11,9,8,8,6,10,8,8,7,6,10,8,7,7,5,9,8,7,6,5,9,7,7,6,5,8,7,7,6,4,8,6,6,5,4,7,6,6,5,3,7,5,6,5,3,6,5,6,4,3,6,5,5,4,2,5,4,5,4,2,5,4,5,3,1,4,3,5,3,1,4,3,4,3,1,3,2,4,2,0,3,2,4,2,0,2,1,3,1,0,2,1,3,1,-1,1,0,3,1,-1,1,0,2,0,-1,0,-1,2,0],
  3: [12,10,15,12,11,12,10,14,12,11,11,9,14,11,10,11,9,13,11,10,10,8,13,10,10,10,8,13,10,10,9,7,12,10,9,9,7,12,9,9,9,7,11,9,9,8,6,11,8,9,8,6,10,8,8,7,5,10,7,8,7,5,9,7,8,7,5,9,6,8,6,4,8,6,7,6,4,8,6,7,6,3,7,5,7,5,3,7,5,7,5,3,6,4,6,4,2,6,4,6,4,2,5,3,6,4,2,5,3,5,3,1,4,2,5,3,1,4,2,5,3,1,3,1,5,2]
};

// One entry for each whole multiple of 260 within half a nominal Venus cycle.
const intervals = [];
for (let n = 1; n <= 65; n++) {
  for (let c = -292; c <= 292; c++) {
    const days = 584*n + c;
    if (days % 260 === 0) intervals.push({n, c, days, drift:8*n + 100*c});
  }
}
intervals.sort((a,b) => Math.abs(a.drift) - Math.abs(b.drift));
const picker = $('#interval');
intervals.forEach(({n,c},i) => {
  const change = c === 0 ? '' : (c < 0 ? ' − ' : ' + ') + Math.abs(c);
  picker.add(new Option(`#${i+1} · ${n} × 584${change}`, i+1));
});

function bar(label, value, maximum, note, color) {
  return `<div class="measure" style="--ink:var(--${color})"><div>${label}<b>${note}</b></div>
    <div class="scale" aria-hidden="true"><i style="width:${100*value/maximum}%"></i></div></div>`;
}

function showVenus(index) {
  picker.selectedIndex = index;
  const {n,c,days,drift} = intervals[index];
  const rises = dawn[$('[name=skyline]:checked').value];
  $$('[data-rank]').forEach(b => b.setAttribute('aria-pressed', +b.dataset.rank === index+1));
  $('[data-step="-1"]').disabled = index === 0;
  $('[data-step="1"]').disabled = index === intervals.length-1;
  $('#v-days').textContent = fmt(days) + ' days';
  $('#v-rounds').textContent = `${days/260} rounds of 260 days · ${(days/365.2422).toFixed(1)} years`;

  // All intervals share the first 61 starting observations. Subtraction cancels the epoch.
  const loss = correction => rises.slice(0,61).reduce((sum,d,i) =>
    sum + Math.abs(d + correction - rises[i+n]), 0) / 61;
  const errors = rises ? [0, Math.round(-0.08*n), c].map(loss) : [0.08*n, 0, drift/100];
  const labels = ['584 days', rises ? '583.92 days, rounded total' : '583.92 days', '1 Ahau interval'];
  const limit = Math.max(6, ...errors.map(Math.abs));
  $('#timing').innerHTML = errors.map((v,i) => {
    const direction = rises || !v ? '' : v < 0 ? ' early' : ' late';
    const note = Math.abs(v).toFixed(rises ? 3 : 2) + ' d' + direction;
    return bar(labels[i],Math.abs(v),limit,note,['paper','jade','sun'][i]);
  }).join('');
  $('#v-caption').textContent = rises ?
    'Mean absolute error from the same 61 modeled dawn starts. Venus must clear the chosen horizon by 3° at dawn.' :
    'The 583.92-day rule is the reference, so its error here is zero. Shorter lines mean smaller errors.';
}
picker.onchange = () => showVenus(picker.selectedIndex);
$$('[data-step]').forEach(b => b.onclick = () => showVenus(picker.selectedIndex + Number(b.dataset.step)));
$$('[data-rank]').forEach(b => b.onclick = () => showVenus(+b.dataset.rank-1));
$$('[name=skyline]').forEach(r => r.onchange = () => showVenus(picker.selectedIndex));
showVenus(0);

// phase2/mars.py, sum of nearest-mark errors in days for all 78 phases.
const marsErrors = [2527,2500,2470,2427,2376,2339,2294,2271,2260,2260,2276,2291,2306,2339,2372,2396,2424,2432,2431,2420,2397,2377,2354,2320,2297,2266,2248,2246,2259,2282,2317,2351,2390,2435,2475,2519,2549,2560,2553,2540,2510,2475,2440,2400,2350,2311,2279,2270,2273,2280,2301,2326,2352,2388,2423,2448,2462,2460,2453,2432,2407,2383,2354,2311,2286,2268,2269,2278,2293,2326,2361,2398,2443,2489,2526,2549,2553,2547];
function showMars() {
  const shift = Number($('[name=mars-shift]:checked').value);
  const phase = shift % 78;
  const score = marsErrors[phase];
  const rank = marsErrors.filter(d => d <= score).length;
  const hits = shift === 0 ? 162 : 0;
  $('#mars-entry').innerHTML = `<b>${hits}/163</b> cycles at day +${78+shift}`;
  // In chronological order, only the second run misses at +78. Both other dates miss every run.
  $('#retro-dots').innerHTML = Array.from({length:163},(_,i) =>
    hits && i !== 1 ? '<i class="hit"></i>' : '<i></i>').join('');
  $('#mars-internal').innerHTML = `<b>${rank}/78</b> placements do at least as well`;
  const x = i => 46 + i*5.33;
  const y = d => 88 - (d-4.5)*106;
  const grid = [4.6,4.9,5.2].map(d =>
    `<text x="0" y="${y(d)+5}">${d} d</text><path d="M42 ${y(d)}H464"/>`).join('');
  const points = marsErrors.map((v,i) =>
    `<circle cx="${x(i)}" cy="${y(v/489)}" r="2.1"/>`).join('');
  $('#mars-plot').innerHTML = grid + points +
    `<circle class="current" cx="${x(phase)}" cy="${y(score/489)}" r="6"/>`;
  $('#mars-caption').textContent = `The gold point averages ${(score/489).toFixed(3)} days from the events. From left to right the pattern shifts by 0 to 77 days. Lower is closer.`;
}
$$('[name=mars-shift]').forEach(r => r.onchange = showMars);
showMars();

function showMoon() {
  // phase2/lunar.py. Keep all 507 worldwide opportunities and 312 visibility labels fixed.
  const extra = $('[name=lunar]:checked').value === '14';
  const [months, possible, matches, p] = extra ? [155,97,58,0.696] : [470,182,117,0.196];
  const expected = 312*possible/507;
  $('#lunar-sample').textContent = `Of ${months} solar misses, ${possible} had a lunar eclipse somewhere on Earth.`;
  $('#lunar-bars').innerHTML = bar('Potentially visible',matches,possible,matches,'jade') +
    bar('Expected by chance',expected,possible,expected.toFixed(2),'sun');
  $('#lunar-p').innerHTML = `<strong>p = ${p}</strong> · Random assignment gives ${matches} or more matches ${(p*100).toFixed(1)}% of the time.`;
}
$$('[name=lunar]').forEach(r => r.onchange = showMoon);
showMoon();

function showSeasons() {
  const start = Number($('[name=period]:checked').value);
  // Day 1 starts on 20 March 950 and returns every 364 days (phase3/seasonal.py).
  const positions = [1,2,4,5,6,7,9,10,11,12];
  const axis = Array.from({length:12},(_,i) => `<span>${i+1}</span>`).join('');
  const years = positions.slice(start,start+5).map((day,i) =>
    `<div aria-label="${950+start+i}, day ${day}"><span>${950+start+i}</span>` +
    Array.from({length:12},(_,j) => `<i class="${j<6 ? 'inside' : ''}">${day===j+1 ? '●' : ''}</i>`).join('') + '</div>');
  $('#drift').innerHTML = '<div aria-hidden="true"><span>Day</span>' + axis + '</div>' + years.join('');
  $('#season-result').innerHTML = `<b>${start ? 0 : 6}/20</b> equinoxes and solstices`;
  $('#season-note').textContent = start ?
    'All five March equinoxes now fall outside the window. Both calendars miss every event.' :
    'Five March equinoxes and one September equinox fall inside. Neither calendar catches a solstice on its exact day.';
}
$$('[name=period]').forEach(r => r.onchange = showSeasons);
showSeasons();
