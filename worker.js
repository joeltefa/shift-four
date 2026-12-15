const base = 'https://cdn.jsdelivr.net/pyodide/v0.27.7/full/';

async function load() {
    importScripts(base + 'pyodide.js');
    const py = await loadPyodide({ indexURL: base });
    const response = await fetch('player.py', { cache: 'no-cache' });
    if (!response.ok) throw Error('Could not load player.py');
    py.FS.writeFile('player.py', await response.text());
    py.runPython("import sys, runpy; sys.argv = ['player.py', 'game.txt', 'move.txt']");

    // Recreate the two files used by the command-line player.
    self.onmessage = ({ data }) => {
        try {
            py.FS.writeFile('game.txt', '4\n' + data.moves.join('\n'));
            const start = performance.now();
            py.runPython("runpy.run_path('player.py', run_name='__main__'); None");
            const move = py.FS.readFile('move.txt', { encoding: 'utf8' }).trim();
            postMessage({ id: data.id, move, ms: Math.round(performance.now() - start) });
        } catch (error) {
            console.error(error);
            postMessage({ error: true });
        }
    };
    postMessage({ ready: true });
}

load().catch(error => {
    console.error(error);
    postMessage({ error: true });
});
