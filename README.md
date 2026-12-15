# Shift Four

A strategy board game AI I built in Python using Minimax and Alpha-Beta Pruning.

**[Play against my AI →](https://joeltefa.github.io/shift-four/)**

## How to play

Pick an arrow to push a disc onto the 4 × 4 board. The discs in its path slide along until they reach a gap. If the line is full, the last disc falls off the other end.

You win when you have more complete rows and columns than your opponent. Diagonals don't count. If the totals are equal, play continues. Whoever recreates an earlier board position loses immediately.

## How the AI works

My player uses Minimax with Alpha-Beta Pruning to look up to six moves ahead, counting both players' moves. It assumes that the opponent will always choose the strongest available response.

Instead of copying the entire board for every possible move, I implemented a function that reverses each simulated move before exploring the next one.

The main functions are:

- `decide()` — selects the best available move.
- `minimax()` — recursively evaluates possible moves and responses.
- `rateBoard()` — estimates the value of a position at the search depth limit.
- `makeMove()` and `reverseMove()` — simulate and undo moves.
- `checkWin()` — determines whether either player has won by completing more lines.

You can find the implementation in [player.py](player.py).

## Evaluation strategy

The most challenging part was deciding how to evaluate a position when the search reaches its depth limit.

I chose a relatively defensive approach. On a 4 × 4 board, three of my own discs in a row are worth 50 points, while three opposing discs in a row cost 300 points.

I chose these weights manually. Rows and columns are also evaluated differently, which leaves room for further improvement.

## Possible improvements

- Experiment with different evaluation weights through automated matches.
- Evaluate rows and columns symmetrically.
- Improve move ordering to increase the effectiveness of Alpha-Beta Pruning.

## Run locally

Requires Python 3.10 or later.

```bash
python3 test_player.py
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [localhost:8000](http://127.0.0.1:8000/) in your browser.

The browser loads Python through Pyodide and runs the AI locally in a Web Worker. The initial loading process requires an internet connection.

## Development

I wrote the Python player. I later used AI assistance to build the web interface, integrate Python into the browser, write tests and fix three issues in the search and win detection.

## Author

[Joel Tefa](https://github.com/joeltefa)
