import sys

inputFile = sys.argv[1]
outputFile = sys.argv[2]

WIN = 1_000_000

with open(inputFile, 'r') as f:
    inputLines = f.readlines()
    size = int(inputLines[0].strip())
    moves = [line.strip() for line in inputLines[1:]]

maxDepth = 4 if size in (5, 6) else 6

# x beginnt. Nach einer geraden Anzahl von Zügen ist also x am Zug.
if len(moves) % 2 == 0:
    myMark = 'x'
    opponentMark = 'o'
else:
    myMark = 'o'
    opponentMark = 'x'

# Hier speichere ich nur die Stellungen aus der echten Partie.
playedBoards = set()


# Ich schiebe die Steine rekursiv weiter, bis ich eine Lücke oder den Rand erreiche.
# Zum Zurückschieben brauche ich entweder die Position der Lücke oder den Stein,
# der auf der anderen Seite herausgefallen ist.
def pushStoneTop(row: int, col: int, board: list, mark: str) -> str | tuple[int, int]:
    if row == size:
        return mark

    if board[row][col] == '-':
        board[row][col] = mark
        return (row, col)

    tempMark = board[row][col]
    board[row][col] = mark
    return pushStoneTop(row + 1, col, board, tempMark)


def pushStoneBottom(row: int, col: int, board: list, mark: str) -> str | tuple[int, int]:
    if row < 0:
        return mark
    if board[row][col] == '-':
        board[row][col] = mark
        return (row, col)

    tempMark = board[row][col]
    board[row][col] = mark
    return pushStoneBottom(row - 1, col, board, tempMark)


def pushStoneLeft(row: int, col: int, board: list, mark: str) -> str | tuple[int, int]:
    if col == size:
        return mark
    if board[row][col] == '-':
        board[row][col] = mark
        return (row, col)

    tempMark = board[row][col]
    board[row][col] = mark
    return pushStoneLeft(row, col + 1, board, tempMark)


def pushStoneRight(row: int, col: int, board: list, mark: str) -> str | tuple[int, int]:
    if col < 0:
        return mark
    if board[row][col] == '-':
        board[row][col] = mark
        return (row, col)

    tempMark = board[row][col]
    board[row][col] = mark
    return pushStoneRight(row, col - 1, board, tempMark)


def makeMove(move: str, playerMark: str, board: list, recordMove=False) -> str | tuple[int, int]:
    moveTuple = (move[0], int(move[1]))

    if moveTuple[0] == 'T':
        lostStone = pushStoneTop(0, moveTuple[1] - 1, board, playerMark)

    elif moveTuple[0] == 'B':
        lostStone = pushStoneBottom(size - 1, moveTuple[1] - 1, board, playerMark)

    elif moveTuple[0] == 'L':
        lostStone = pushStoneLeft(moveTuple[1] - 1, 0, board, playerMark)

    else:
        lostStone = pushStoneRight(moveTuple[1] - 1, size - 1, board, playerMark)

    if recordMove:
        playedBoards.add(tuple(tuple(row) for row in board))

    return lostStone


# Vom Ende der verschobenen Steine aus in die Gegenrichtung schieben.
def reverseMove(move: str, stoneToPush: str, board: list, coords: tuple[int, int] | None) -> None:
    moveTuple = (move[0], int(move[1]))

    if moveTuple[0] == 'T':
        if coords:
            startRow = coords[0]
        else:
            startRow = size - 1
        pushStoneBottom(startRow, moveTuple[1] - 1, board, stoneToPush)
    elif moveTuple[0] == 'B':
        if coords:
            startRow = coords[0]
        else:
            startRow = 0
        pushStoneTop(startRow, moveTuple[1] - 1, board, stoneToPush)
    elif moveTuple[0] == 'L':
        if coords:
            startCol = coords[1]
        else:
            startCol = size - 1
        pushStoneRight(moveTuple[1] - 1, startCol, board, stoneToPush)
    else:
        if coords:
            startCol = coords[1]
        else:
            startCol = 0
        pushStoneLeft(moveTuple[1] - 1, startCol, board, stoneToPush)


def buildBoard(moveHistory):
    board = [['-' for _ in range(size)] for _ in range(size)]

    for i in range(len(moveHistory)):
        if i % 2 == 0:
            makeMove(moveHistory[i], 'x', board, recordMove=True)
        else:
            makeMove(moveHistory[i], 'o', board, recordMove=True)
    return board


# Bei Gleichstand wird weitergespielt. Diagonalen zählen nicht.
def checkWin(board: list) -> str | None:
    lines = {'x': 0, 'o': 0}

    for row in board:
        if len(set(row)) == 1 and row[0] != '-':
            lines[row[0]] += 1

    for col in range(len(board)):
        currentCol = []
        for row in range(len(board)):
            currentCol.append(board[row][col])
        if len(set(currentCol)) == 1 and currentCol[0] != '-':
            lines[currentCol[0]] += 1

    if lines['x'] != lines['o']:
        return 'x' if lines['x'] > lines['o'] else 'o'

    return None


# An der Suchgrenze schätze ich, wie gut das Brett für mich ist.
def rateBoard(board: list) -> int:
    win = checkWin(board)
    if win == myMark:
        return WIN
    if win == opponentMark:
        return -WIN

    score = 0
    myStones = 0
    oppStones = 0

    for row in board:
        myStones += row.count(myMark)
        oppStones += row.count(opponentMark)
        # Eine fast volle Reihe des Gegners wiegt für mich schwerer als meine eigene.
        if row.count(myMark) == size - 1:
            score += 50
        if row.count(opponentMark) == size - 1:
            score -= 300

    score -= oppStones
    score += myStones

    for col in range(size):
        colCount = {'x': 0, 'o': 0, '-': 0}
        for row in range(size):
            disc = board[row][col]
            colCount[disc] += 1

        if colCount[myMark] > colCount[opponentMark]:
            score += colCount[myMark] * 3
        elif colCount[myMark] < colCount[opponentMark]:
            score -= colCount[opponentMark] * 3

    return score


def minimax(
    myTurn: bool, board: list, depth: int, tempMoveHistory=None,
    alpha=float('-inf'), beta=float('inf')
):
    if tempMoveHistory is None:
        tempMoveHistory = set()

    if not myTurn:
        currentPlayer = opponentMark
    else:
        currentPlayer = myMark

    board_tuple = tuple(tuple(row) for row in board)

    # Wer eine Stellung wiederholt, verliert. Der letzte Zug kam vom anderen Spieler.
    if board_tuple in tempMoveHistory or board_tuple in playedBoards:
        loser = ['x', 'o']
        loser.remove(currentPlayer)
        if loser[0] == myMark:
            return -WIN + depth
        else:
            return WIN - depth

    # Lieber früh gewinnen und eine unvermeidbare Niederlage hinauszögern.
    winner = checkWin(board)
    if winner == myMark:
        return WIN - depth
    elif winner is not None:
        return -WIN + depth

    if depth >= maxDepth:
        return rateBoard(board)

    # Jeder Zweig bekommt seine eigene Kopie der bisherigen Stellungen.
    tempMoveHistory = tempMoveHistory | {board_tuple}

    directions = ('T', 'B', 'L', 'R')

    if myTurn:
        highScore = float('-inf')
        for d in directions:
            for i in range(1, size + 1):

                currentMove = d + str(i)
                lostStone = makeMove(currentMove, myMark, board)

                newScore = minimax(False, board, depth + 1, tempMoveHistory, alpha, beta)
                if isinstance(lostStone, str):
                    reverseMove(currentMove, lostStone, board, None)
                elif isinstance(lostStone, tuple):
                    reverseMove(currentMove, '-', board, lostStone)

                highScore = max(newScore, highScore)

                alpha = max(highScore, alpha)
                if alpha >= beta:
                    return highScore
        return highScore

    else:
        lowScore = float('inf')
        for d in directions:
            for i in range(1, size + 1):
                currentMove = d + str(i)
                lostStone = makeMove(currentMove, opponentMark, board)
                newScore = minimax(True, board, depth + 1, tempMoveHistory, alpha, beta)

                if isinstance(lostStone, str):
                    reverseMove(currentMove, lostStone, board, None)
                elif isinstance(lostStone, tuple):
                    reverseMove(currentMove, '-', board, lostStone)

                lowScore = min(newScore, lowScore)

                beta = min(lowScore, beta)
                if alpha >= beta:
                    return lowScore
        return lowScore


def decide(board):
    resultPower = float('-inf')
    resultMove = ''
    directions = ('T', 'B', 'L', 'R')
    for d in directions:
        for i in range(1, size + 1):
            currentMove = d + str(i)

            lostStone = makeMove(currentMove, myMark, board)
            movePower = minimax(False, board, 1, alpha=resultPower)

            if isinstance(lostStone, str):
                reverseMove(currentMove, lostStone, board, None)
            elif isinstance(lostStone, tuple):
                reverseMove(currentMove, '-', board, lostStone)

            if movePower > resultPower:
                resultPower = movePower
                resultMove = currentMove
    return resultMove


with open(outputFile, 'w') as f:
    f.write(decide(buildBoard(moves)))
