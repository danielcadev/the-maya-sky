'use strict';

const $ = selector => document.querySelector(selector);
const $$ = selector => [...document.querySelectorAll(selector)];
const fmt = n => n.toLocaleString('en-US');
const motion = matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth';
const parts = ['months', 'warnings', 'groups'];
const tables = ['venus', 'mars', 'moon', 'seasons'];
const base = 'research/results/restarts/';

// These research extracts contain plain fields with no embedded commas or quotes.
async function table(path) {
  const response = await fetch(path + '.csv');
  if (!response.ok) throw Error(path);
  const text = (await response.text()).trim();
  if (text.includes('"')) throw Error('Unexpected quoted fields in ' + path);
  const [header, ...lines] = text.split(/\r?\n/);
  const fields = header.split(',');
  return lines.map(line => {
    const cells = line.split(',');
    return Object.fromEntries(fields.map((field, i) => [field, cells[i]]));
  });
}

function showPart(name, scroll = false) {
  const section = tables.includes(name) ? tables : parts;
  for (const part of section) {
    const link = $('.tabs a[href="#' + part + '"]');
    $('#' + part).hidden = part !== name;
    if (part === name) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  }
  if (scroll) $('#' + name).closest('section').scrollIntoView({behavior:motion});
}
for (const link of $$('.tabs a, .next, .cta')) {
  link.addEventListener('click', e => {
    if (e.ctrlKey || e.shiftKey || e.metaKey || e.altKey) return;
    e.preventDefault();
    const name = link.hash === '#findings' ? 'months' : link.hash.slice(1);
    if (location.hash !== '#' + name) history.pushState(null, '', '#' + name);
    showPart(name, true);
    $('.tabs a[href="#' + name + '"]').focus({preventScroll:true});
  });
}
function fromUrl() {
  const name = location.hash.slice(1);
  if (parts.includes(name) || tables.includes(name)) showPart(name, true);
  else showPart('months');
}
window.addEventListener('hashchange', fromUrl);
fromUrl();

// Manuscript page numbers 51–58 correspond to SLUB images 54–61.
const viewer = $('#viewer');
let page = 53;
const captions = [
  'The highlighted total in the lower half ends at month 211.',
  'The highlighted total in the lower half ends at month 223.',
  'Start at the upper left. The first six positions of the eclipse table run across the top half.',
  'The fifth position in the upper half gives 1,919 days at month 65.',
  'The highlighted total in the upper half ends at month 94.',
  'The four positions on the upper half correspond to months 111 through 129.',
  'In the upper half, the last entry before the drawing corresponds to month 152.',
  'At the end of the upper row, return to page 51 and read the lower row through page 58.'
];
// Upper numerals in the 1000 × 2024 scans. The highlight is a separate overlay.
const numerals = {
  51: [704,1195,132,208,'17 × 360 + 5 × 20 + 10 = 6,230 days.'],
  52: [563,1223,100,201,'18 × 360 + 5 × 20 + 5 = 6,585 days.'],
  55: [570,294,109,169,'7 × 360 + 12 × 20 + 16 = 2,776 days.']
};
function zoom(on) {
  $('.scan').classList.toggle('large', on);
  $('#magnify span').textContent = on ? 'Zoom out' : 'Zoom in';
  const scan = $('.scan');
  const [x,y,w,h] = numerals[page] || [0,0,1000,0];
  scan.scrollTop = on ? scan.scrollHeight*(y+h/2)/2024 - scan.clientHeight/2 : 0;
  scan.scrollLeft = scan.scrollWidth*(x+w/2)/1000 - scan.clientWidth/2;
}
function showPage(n) {
  page = n;
  $('#folio').src = 'site/d' + n + '.jpg';
  $('#folio').alt = 'Dresden Codex page ' + n + ', a scan of two registers of Maya calendar figures, bars and dots';
  $('#page-number').textContent = 'Page ' + n + ' · ' + (n-50) + ' of 8';
  $('#page-note').textContent = captions[n-51];
  const mark = $('#number-mark');
  mark.hidden = !numerals[n];
  if (numerals[n]) {
    const [x,y,w,h,sum] = numerals[n];
    Object.assign(mark.style,{left:x/10+'%',top:y/20.24+'%',width:w/10+'%',height:h/20.24+'%'});
    $('#page-note').append(' ', sum);
  }
  $('#original').href = 'https://digital.slub-dresden.de/id280742827/' + (n+3);
  $('[data-page="-1"]').disabled = n === 51;
  $('[data-page="1"]').disabled = n === 58;
  zoom(false);
}
document.addEventListener('click', e => {
  const btn = e.target.closest('button');
  if (e.target.tagName === 'DIALOG') {
    const r = e.target.getBoundingClientRect();
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) e.target.close();
  }
  if (!btn) return;
  const d = btn.dataset;
  if (btn.matches('.close')) btn.closest('dialog').close();
  if (d.open || d.folio) {
    $('dialog[open]')?.close();
    if (d.folio) showPage(+d.folio);
    $('#' + (d.open || 'viewer')).showModal();
  }
  if (d.page) showPage(page + Number(d.page));
});
viewer.addEventListener('keydown', e => {
  if (e.key === 'ArrowLeft' && page > 51) showPage(page - 1);
  if (e.key === 'ArrowRight' && page < 58) showPage(page + 1);
});
$('#magnify').onclick = $('#folio').onclick = () => zoom(!$('.scan').classList.contains('large'));

// One revolution is 1,655 lunar months. Each ring uses a different position for 223.
function monthWheel(rows) {
  const data = rows.filter(r => r.mask === 'intended' && r.policy === 'retain');
  const changes = data.filter(r => +r.informative).map(r => +r.offset);
  const flags = new Map(data.map(r => [+r.offset, [r.M1,r.M2,r.M3,r.M4,r.M5].map(Number)]));
  const angle = m => m * 360 / 1655;
  const radius = i => 192 - 13*i;
  function point(m,r) {
    const a = angle(m) * Math.PI/180;
    return [(r*Math.sin(a)).toFixed(2), (-r*Math.cos(a)).toFixed(2)];
  }
  const wheel = $('#wheel');
  const orders = [0,1,2,3,4];
  let drawing = '<g aria-hidden="true"><circle class="track" r="209"/><circle class="track" r="123"/>';
  for (const i of orders) {
    const r = radius(i);
    let path = '';
    for (const [m,on] of flags) {
      if (on[i]) path += 'M' + point(m,r-4.5) + 'L' + point(m,r+4.5);
    }
    drawing += `<circle class="track" r="${r}"/><path class="ticks" d="${path}"/>`;
  }
  drawing += `<path id="needle" stroke="#f2c47c" stroke-width="1.5" d="M0 -126V-208"/>
    <g text-anchor="middle"><text class="center" y="-64">Month</text>
    <text id="display-month" class="big" y="32"></text>
    <text id="display-count" class="center" y="67"></text></g></g>`;
  for (const m of changes) {
    const [x,y] = point(m,209);
    const side = Math.abs(x) > 140;
    const [lx,ly] = side ? [+x + Math.sign(x)*16, +y] : point(m,232);
    const ticks = flags.get(m).map((on,i) => on ? `<rect x="-2" y="${-radius(i)-5}" width="4" height="10" rx="1" fill="currentColor"/>` : '').join('');
    drawing += `<g role="button" tabindex="0" class="mark" data-month="${m}" aria-label="Compare month ${m}">
      <g transform="rotate(${angle(m)})"><path d="M0 -131V-209" stroke="currentColor" stroke-opacity=".45"/>${ticks}
      <rect x="-25" y="-247" width="50" height="119" fill="transparent"/></g>
      <circle cx="${x}" cy="${y}" r="6" fill="currentColor"/>
      <circle cx="${x}" cy="${y}" r="10.5" class="halo"/>
      <text x="${lx}" y="${+ly+5}" text-anchor="${side ? (x < 0 ? 'end' : 'start') : 'middle'}">${fmt(m)}</text></g>`;
  }
  wheel.innerHTML = drawing;
  $('#orders').innerHTML = orders.map(i =>
    `<div class="order"><span>Order ${i+1}</span><span class="segments">${orders.map(j => i === j ?
      '<span class="short">223</span>' : '<span>358</span>').join('')}</span><span class="outcome"></span></div>`).join('');

  let current;
  function choose(month) {
    const on = flags.get(month) || [0,0,0,0,0];
    const count = on.reduce((x,y) => x+y);
    current = month;
    $('#month').value = month;
    $('#display-month').textContent = fmt(month);
    $('#display-month').style.fontSize = month > 999 ? '72px' : '96px';
    $('#display-count').textContent = count === 1 ? '1 order flags it' : (count || 'No') + ' orders flag it';
    $('#needle').setAttribute('transform','rotate(' + angle(month) + ')');
    $$('.mark').forEach(el => {
      const active = +el.dataset.month === month;
      el.classList.toggle('on', active);
      el.setAttribute('aria-pressed', active);
    });
    $$('.outcome').forEach((out,i) => {
      out.textContent = on[i] ? 'Warning' : 'Quiet';
      out.classList.toggle('hit', !!on[i]);
    });
    const agreement = count === 0 || count === 5;
    $('#month-note').textContent = 'Month ' + fmt(month) + ' · ' + (agreement ?
      (count ? 'Every order gives a warning.' : 'No order gives a warning.') :
      (count === 1 ? 'One order gives a warning.' : count + ' orders give a warning.')) +
      ' Type any month from 1 to 1,655 or use the arrows to jump to the next difference.';
  }
  $('#month').onchange = e => choose(e.target.validity.valid && e.target.value ? +e.target.value : current);
  $('#month').onkeydown = e => { if (e.key === 'Enter') e.target.blur(); };
  for (const el of $$('[data-change]')) el.onclick = () => choose(+el.dataset.change > 0 ?
    changes.find(n => n > current) || changes[0] : [...changes].reverse().find(n => n < current) || changes.at(-1));
  for (const el of $$('[data-month]')) {
    el.addEventListener('click', () => {
      choose(+el.dataset.month);
      if (!wheel.contains(el)) wheel.scrollIntoView({block:'center', behavior:motion});
    });
    if (wheel.contains(el)) el.onkeydown = e => {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); choose(+el.dataset.month); }
    };
  }
  choose(changes[0]);
}

// A regenerated schedule inherits 358's event list except at the recorded differences.
function compare(events, pairs, exceptions) {
  const regional = r => r.period === '1151-1500' && r.target === 'primary';
  const sample = events.filter(r => regional(r) && r.mask === 'intended' && r.policy === 'retain');
  const pick = $('#event');
  const months = 'January February March April May June July August September October November December'.split(' ');
  const when = iso => {
    const [y,m,d] = iso.split('-');
    return +d + ' ' + months[m-1] + ' ' + y;
  };
  let models;
  function focusEvent(i) {
    pick.selectedIndex = (i+pick.length) % pick.length;
    $$('#plots .dots').forEach(plot => {
      plot.querySelector('.selected')?.classList.remove('selected');
      plot.children[pick.selectedIndex].classList.add('selected');
    });
    const hits = models.filter(m => m.flags[pick.selectedIndex]).map(m => m.short);
    $('#event-note').textContent = hits.length === 3 ? 'All three rules flag this eclipse month.' :
      hits.length === 0 ? 'All three rules miss this eclipse month.' : 'Caught by ' + hits.join(' and ') + '.';
  }
  function update() {
    const start = $('[name=start]:checked').value;
    const match = r => regional(r) && r.start === start && r.terminal === 'forced' &&
      r.mode === 'regenerated' && r.nodal_days === $('#spacing').value;
    const fixed = pairs.find(r => match(r) && r.reference === '405');
    const early = pairs.find(r => match(r) && r.reference === '358');
    const changes = new Map(exceptions.filter(match).map(r => [r.k, +r.regenerated]));
    const list = sample.filter(r => r.start === start);
    const selected = pick.value || '1200-07-12';
    pick.replaceChildren(...list.map(r => new Option(when(r.date), r.date)));
    models = [
      {name:'Repeat after 405 months', short:'the repeated 405', count:+fixed.ref_warnings, flags:list.map(r => +r[405])},
      {name:'Restart after 358 months', short:'the 358 restart', count:+early.ref_warnings, flags:list.map(r => +r[358])},
      {name:'Recalculate every 405', short:'the recalculated 405', count:+early.ref_warnings + +early.only_block_alerts - +early.only_ref_alerts,
       flags:list.map(r => changes.get(r.k) ?? +r[358])}
    ];
    $('#plots').innerHTML = models.map(model => {
      const hits = model.flags.reduce((a,b) => a+b);
      return `<section class="plot"><h4>${model.name}<span><strong>${hits} hits</strong> / ${model.count} warnings</span></h4>
        <div class="dots" aria-hidden="true">${model.flags.map((v,i) => `<i data-i="${i}" class="${v ? 'hit' : ''}" title="${when(list[i].date)} · ${v ? 'Hit' : 'Miss'}"></i>`).join('')}</div></section>`;
    }).join('');
    const delta = +early.only_block - +early.only_ref;
    const cost = models[1].count - models[2].count;
    const difference = changes.size ?
      `${Math.abs(delta)} ${delta > 0 ? 'more' : 'fewer'} eclipse` : `the same ${early.both} eclipses`;
    const note = changes.size ? ` The rules disagree on ${changes.size} ${changes.size === 1 ? 'event' : 'events'}.` : '';
    $('#warning-note').innerHTML = `Compared with the 358 restart, recalculation catches <strong>${difference}</strong> with <strong>${cost} fewer warnings</strong>.${note}`;
    focusEvent(Math.max(0, list.findIndex(r => r.date === selected)));
  }
  $('#plots').onclick = e => { if (e.target.hasAttribute('data-i')) focusEvent(+e.target.dataset.i); };
  pick.onchange = () => focusEvent(pick.selectedIndex);
  $$('[data-event]').forEach(btn => btn.onclick = () => focusEvent(pick.selectedIndex + +btn.dataset.event));
  $$('[name=start], #spacing').forEach(el => el.onchange = update);
  update();
}

// For a fixed number of groups, 5*f + 6*s = months fixes both group sizes.
// Each six-month group can add exactly one day to the minimum.
function bounds(months, groups) {
  const fives = 6*groups - months, sixes = months - 5*groups;
  if (fives < 0 || sixes < 0) return null;
  const min = 148*fives + 177*sixes;
  return {min, max:min + sixes};
}
function calendar(stations, upper) {
  const ends = [94,211,223].map(m => stations.find(r => +r.lunation === m));
  function update() {
    const choice = $('[name=reading]:checked').value;
    const day = ends.map(r => choice === 'upper' ? +upper.find(u => u.column === r.column).upper_raw : +r.days_fig1);
    if (choice === 'shift') day[1] += 1;
    const smallest = [], largest = [];
    $('#stretches').innerHTML = ends.map((r,i) => {
      const start = i ? +ends[i-1].lunation : 0;
      const m = +r.lunation-start, days = day[i] - (day[i-1] || 0);
      const fits = [];
      for (let g = Math.ceil(m/6); g <= m/5; ++g) {
        const b = bounds(m,g);
        if (b.min <= days && days <= b.max) fits.push(g);
      }
      const n = fits[0], extra = bounds(m,n+1), allowed = fits.length > 1;
      smallest.push(n);
      largest.push(fits.at(-1));
      const why = !extra ? `${n+1} groups need at least ${5*(n+1)} months. Only ${m} are available.` :
        `${n+1} groups need at least ${fmt(extra.min)} days. ${allowed ? 'An extra group fits.' : 'That is ' + (extra.min - days) + (extra.min-days === 1 ? ' day' : ' days') + ' too many.'}`;
      return `<section class="stretch">
        <h4>Months ${start}–${r.lunation}<button data-folio="${parseInt(r.page)}" aria-label="View page ${r.page}"><svg class="icon"><use href="#page"/></svg>D${r.page}</button></h4>
        <p class="fine">Day ${fmt(day[i-1] || 0)} to ${fmt(day[i])} · ${fmt(days)} days · <b>${fits.join(' or ')} groups</b></p>
        <div class="group-marks" aria-hidden="true">${'<i></i>'.repeat(n)}<i class="${allowed ? 'extra' : 'blocked'}"></i></div>
        <p class="fine">${why}</p></section>`;
    }).join('');
    const equation = counts => counts.join(' + ') + ' = ' + counts.reduce((a,b) => a+b);
    const both = equation(smallest) !== equation(largest);
    $('#total').innerHTML = equation(smallest) + (both ? '<br>' + equation(largest) : '');
    $('#group-note').innerHTML = both ?
      'Adding one day at month 211 allows <strong>both 38 and 39 groups</strong>. This is a hypothetical change. The manuscript does not supply this extra day.' :
      'Only <strong>38 groups</strong> fit. No reading of the lunar age on Copán’s Stela N is needed. Try changing the middle date to day 6,232.';
  }
  $$('[name=reading]').forEach(el => el.onchange = update);
  update();
}

async function load() {
  try {
    const [phases, events, pairs, differences, stations, upper] = await Promise.all([
      table(base+'phase_offsets'), table(base+'events'), table(base+'block_pairs'), table(base+'block_exclusive'),
      table('research/data/stations'), table('research/data/evidence/guthe_1921')
    ]);
    monthWheel(phases);
    compare(events, pairs, differences);
    calendar(stations, upper);
    $('#status').hidden = true;
    const name = location.hash.slice(1);
    if (parts.includes(name) || tables.includes(name)) $('#' + name).closest('section').scrollIntoView();
  } catch (error) {
    console.error(error);
    $('#status').innerHTML = 'The research tables could not load. <a href="">Try again</a> or <a href="https://github.com/danielcadev/the-maya-sky#three-findings">read the findings on GitHub</a>.';
  }
}
load();
