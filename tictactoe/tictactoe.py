"""
Tic Tac Toe Player
"""

import math
from copy import deepcopy

X = "X"
O = "O"
EMPTY = None


def initial_state():
    """
    Returns starting state of the board.
    """
    return [[EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY]]


def player(board: list):
    """
    Returns player who has the next turn on a board.
    """

    # Xs turn (is also the starting player)
    if sum(board[i].count(X) for i in range(len(board))) <= sum(board[i].count(O) for i in range(len(board))):
        return X
    
    # Os turn
    else:
        return O


def actions(board):
    """
    Returns set of all possible actions (i, j) available on the board.
    """
    possible_actions = set()

    for i in range(len(board)):
        for j in range(len(board[i])):
            if board[i][j] == EMPTY:
                possible_actions.add((i, j))

    return possible_actions


def result(board, action):
    """
    Returns the board that results from making move (i, j) on the board.
    """

    # Raise an error if the action is invalid
    if action not in actions(board):
        raise ValueError("Invalid action")
    
    # Create a deep copy of the board and mutate the copy
    new_board = deepcopy(board)
    new_board[action[0]][action[1]] = player(board)

    return new_board


def winner(board):
    """
    Returns the winner of the game, if there is one.
    """

    # Winner if 3 in a row horizontally, vertically or diagonally
    
    for i in range(len(board)):
        # Check horizontally
        if (board[i][0] == board[i][1] == board[i][2]) and board[i][0] != EMPTY:
            return board[i][0]
        
        # Check vertically
        if (board[0][i] == board[1][i] == board[2][i]) and board[0][i] != EMPTY:
            return board[0][i]
        
    # Check diagnoally
    if (board[0][0] == board[1][1] == board[2][2]) and board[0][0] != EMPTY:
        return board[0][0]
    if (board[0][2] == board[1][1] == board[2][0]) and board[1][1] != EMPTY:
        return board[0][2]

    return None


def terminal(board) -> bool:
    """
    Returns True if game is over, False otherwise.
    """

    # Game over: Someone has won or there are no more actions to take
    if winner(board) != None or len(actions(board)) == 0:
        return True
    
    return False


def utility(board) -> int:
    """
    Returns 1 if X has won the game, -1 if O has won, 0 otherwise.
    """
    if winner(board) == X:
        return 1
    elif winner(board) == O:
        return -1
    else:
        return 0


def minimax(board):
    """
    Returns the optimal action for the current player on the board.
    """

    action = ()
    
    def maximize(board):
        v = -math.inf
        best_action = None

        if terminal(board):
            return utility(board), None
        
        for action in actions(board):
            res = result(board, action)
            v_old = v
            v = max(v, minimize(res)[0])
            if v > v_old:
                best_action = action
        return v, best_action
    
    def minimize(board):
        v = math.inf
        best_action = None

        if terminal(board):
            return utility(board), None
        
        for action in actions(board):
            res = result(board, action)
            v_old = v
            v = min(v, maximize(res)[0])
            if v < v_old:
                print("juhu")
                print(action)
                best_action = action
        return v, best_action

    # Player X wants to maximize
    if player(board) == X:
        v, action = maximize(board)
    
    # Player 0 wants to minimize
    elif player(board) == O:
        print("minimize")
        v, action = minimize(board)
    
    print(f"best action: {action}")
    return action
