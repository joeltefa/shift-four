import runpy
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch


def board(*rows):
    return list(map(list, rows))


with tempfile.TemporaryDirectory() as folder:
    src = Path(folder) / 'game'
    dst = Path(folder) / 'reply'
    src.write_text('4\n')
    with patch.object(sys, 'argv', ['player.py', str(src), str(dst)]):
        ai = runpy.run_path('player.py')
    assert dst.read_text() == 'T2'

winner = ai['checkWin']
search = ai['minimax']
tie = board('xxxx', 'oooo', '----', '----')
assert winner(tie) is None
assert winner(board('xxxx', 'oooo', 'oooo', '----')) == 'o'
assert winner(board(*['xoo-'] * 4)) == 'o'
assert winner(board('x---', '-x--', '--x-', '---x')) is None
assert winner(board('xxxx', 'ooox', '-xx-', '-x-x')) == 'x'

# An immediate win beats a later win, which beats any estimated score.
win = board('xxxx', '----', '----', '----')
position = board('xxx-', '----', '----', '----')
assert search(False, win, 1) > search(False, win, 6) > ai['rateBoard'](position)

# A repeated position is a loss even at the depth limit.
path = {tuple(map(tuple, tie))}
assert search(False, tie, 6, path) == -999994
assert search(True, tie, 6, path) == 999994

# Neither a cutoff nor a complete search should change the parent's state.
before = path.copy()
search(True, position, 5, path, beta=-1000001)
assert path == before and position == board('xxx-', '----', '----', '----')
assert search(True, position, 4, path) == 999995
assert path == before and position == board('xxx-', '----', '----', '----')
print('Player checks passed')
