const $ = id => document.getElementById(id);
const lines = Array.from({ length: 8 }, (_, i) => [0, 1, 2, 3].map(j => i < 4 ? 4 * i + j : 4 * j + i - 4));
const names = { T: 'Top', B: 'Bottom', L: 'Left', R: 'Right' };
const cells = [], buttons = {}, routes = {};
let states, first, over, worker, ready = false, failed = false, request = 0, timer;
const current = () => states[states.length - 1];
const aiTurn = () => states.length % 2 === Number(first);
for (let r = 0; r < 6; r++)
    for (let c = 0; c < 6; c++) {
        const edge = r === 0 || r === 5, side = c === 0 || c === 5;
        if (edge && side) {
            $('grid').append(document.createElement('div'));
            continue;
        }
        if (!edge && !side) {
            const el = document.createElement('div');
            cells.push(el);
            $('grid').append(el);
            continue;
        }
        const d = edge ? r ? 'B' : 'T' : c ? 'R' : 'L', i = edge ? c : r, m = d + i, b = document.createElement('button');
        const line = lines[i - 1 + (edge ? 4 : 0)];
        routes[m] = 'BR'.includes(d) ? [...line].reverse() : line;
        buttons[m] = b;
        b.textContent = { T: '↓', B: '↑', L: '→', R: '←' }[d];
        b.setAttribute('aria-label', names[d] + ' ' + i);
        b.onclick = () => { if (!over && !aiTurn() && !failed) {
            apply(m, 'x');
            respond();
        } };
        b.onmouseenter = () => highlight(m);
        b.onmouseleave = () => highlight(null);
        $('grid').append(b);
    }
function highlight(m) { cells.forEach((e, i) => e.classList.toggle('path', !!m && !aiTurn() && !over && routes[m].includes(i))); }
function complete(s, p) { return lines.filter(l => l.every(i => s[i] === p)); }
function render(animate = false) {
    const { s, m, stats, victor } = current(), d = m?.[0];
    cells.forEach((el, i) => {
        const p = s[i], changed = animate && states.at(-2)?.s[i] !== p;
        el.className = 'cell' + (victor && complete(s, victor).some(l => l.includes(i)) ? ' win' : '');
        el.innerHTML = p === '-' ? '' : '<i class="chip ' + p + (changed ? ' drop' : '') + '"></i>';
        el.setAttribute('aria-label', 'Row ' + (1 + (i >> 2)) + ', column ' + (1 + i % 4) + ': ' + ({ x: 'blue', o: 'orange', '-': 'empty' }[p]));
        el.style.setProperty('--dx', d === 'L' ? '-90%' : d === 'R' ? '90%' : '0%');
        el.style.setProperty('--dy', d === 'T' ? '-90%' : d === 'B' ? '90%' : '0%');
    });
    for (const a in buttons) {
        buttons[a].disabled = failed || aiTurn() || !!over;
        buttons[a].className = a === m ? 'last' : '';
    }
    $('turn').textContent = 'Move ' + (states.length - 1);
    $('status').textContent = over || (failed ? 'Python unavailable. Check your connection.' : aiTurn() ? (ready ? 'AI is thinking…' : 'Loading Python…') : 'Your turn · Pick an arrow');
    $('retry').hidden = !failed;
    $('undo').disabled = states.length <= 1 + Number(first);
    $('time').textContent = stats ? stats.ms + ' ms' : '—';
    $('last').textContent = stats ? names[stats.move[0]] + ' ' + stats.move[1] : '—';
}
function apply(m, p, stats = current().stats) {
    const a = [...current().s];
    let token = p;
    for (const i of routes[m]) {
        [a[i], token] = [token, a[i]];
        if (token === '-')
            break;
    }
    const s = a.join(''), repeat = states.some(a => a.s === s);
    const diff = complete(s, 'x').length - complete(s, 'o').length;
    const victor = repeat ? (p === 'x' ? 'o' : 'x') : diff > 0 ? 'x' : diff < 0 ? 'o' : null;
    if (victor)
        over = (victor === 'x' ? 'You win!' : 'AI wins!') + (repeat ? ' Repeated position.' : ' Line advantage.');
    states.push({ s, m, p, stats, victor });
    render(true);
}
function respond() {
    if (!ready || over || !aiTurn())
        return;
    clearTimeout(timer);
    timer = setTimeout(fail, 60000);
    worker.postMessage({ id: ++request, moves: states.slice(1).map(a => a.m) });
}
function fail() { clearTimeout(timer); worker?.terminate(); failed = true; ready = false; render(); }
function start() {
    failed = false;
    ready = false;
    render();
    timer = setTimeout(fail, 90000);
    try {
        worker = new Worker('worker.js');
    }
    catch {
        fail();
        return;
    }
    worker.onerror = fail;
    worker.onmessage = ({ data }) => {
        if (data.error)
            return fail();
        if (data.ready) {
            clearTimeout(timer);
            ready = true;
            render();
            respond();
            return;
        }
        if (data.id !== request || over || !aiTurn())
            return;
        clearTimeout(timer);
        if (!Object.hasOwn(routes, data.move))
            return fail();
        apply(data.move, 'o', data);
    };
}
function cancel() { request++; if (ready)
    clearTimeout(timer); }
function reset(ai) {
    cancel();
    states = [{ s: '-'.repeat(16) }];
    first = ai;
    over = '';
    render();
    respond();
}
$('undo').onclick = () => {
    if (states.length <= 1 + Number(first))
        return;
    cancel();
    if (current().p === 'o')
        states.pop();
    states.pop();
    over = '';
    render();
};
$('reset').onclick = () => reset(false);
$('swap').onclick = () => reset(true);
$('retry').onclick = start;
reset(false);
start();
