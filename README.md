# Shift Four

I built a Python player for a 4 × 4 board game. You can play against it in the browser or read the [Python source](player.py).

## How to play

Pick an arrow to push a disc onto the board. The discs in its path slide along until they reach a gap. If the line is full, the last disc falls off the other end.

You win when you have more complete rows and columns than your opponent. Diagonals don't count. If the totals are equal, play continues. Whoever recreates an earlier board position loses immediately.

## How I chose a move

My player uses minimax with alpha-beta pruning. It looks up to six turns ahead, counting each player's move as one turn. Rather than copying the board for every candidate move, I undo each push before trying the next one.

The tricky part was deciding what a position is worth when the search stops. On a 4 × 4 board I give myself 50 points for three discs in a row and subtract 300 if my opponent has three in a row. I picked those numbers by hand. I still use a different rule for columns, so rotating the board can change the score.

## Run locally

From the project directory, with Python 3.10 or later installed, run

```sh
python3 test_player.py
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [localhost:8000](http://127.0.0.1:8000/). The browser downloads Pyodide from jsDelivr and runs player.py locally. The first move may take a few seconds.

## Development

I wrote the Python player. I later used AI to build the web interface, connect it to Python, write tests and help fix three issues in the search and win detection.
