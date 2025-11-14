from logic import *

AKnight = Symbol("A is a Knight")
AKnave = Symbol("A is a Knave")

BKnight = Symbol("B is a Knight")
BKnave = Symbol("B is a Knave")

CKnight = Symbol("C is a Knight")
CKnave = Symbol("C is a Knave")

# Puzzle 0
# A says "I am both a knight and a knave."
knowledge0 = And(
    Or(AKnight, AKnave),  # it can only be either a knight or a knave
    Implication(
        AKnave, Not(And(AKnight, AKnave))
    ),  # if it is a knave, the statement is false
    Implication(
        AKnight, And(AKnight, AKnave)
    ),  # if it is a knight, the statement is true
)

# Puzzle 1
# A says "We are both knaves."
# B says nothing.
knowledge1 = And(
    Or(AKnight, AKnave),  # A can only be either a knight or a knave
    Or(BKnight, BKnave),  # B can only be either a knight or a knave
    Implication(
        AKnight, And(AKnave, BKnave)
    ),  # if A is a knight, the statement is true
    Implication(
        AKnave, Not(And(AKnave, BKnave))
    ),  # if A is a knave, the statement is false
)

# Puzzle 2
# A says "We are the same kind."
# B says "We are of different kinds."
knowledge2 = And(
    Or(AKnight, AKnave),  # A can only be either a knight or a knave
    Or(BKnight, BKnave),  # B can only be either a knight or a knave
    Implication(
        AKnight, And(AKnight, BKnight)
    ),  # if A is a knight, both are of the same kind
    Implication(
        AKnave, Or(And(AKnight, Not(BKnight)), And(AKnave, Not(BKnave)))
    ),  # if A is a knave, both are different kinds
    Implication(
        BKnight, Or(And(AKnight, Not(BKnight)), And(AKnave, Not(BKnave)))
    ),  # if B is a knight, both are of different kind
    Implication(
        BKnave, And(AKnave, BKnave)
    ),  # if B is a knave, both are of the same kind
)

# Puzzle 3
# A says either "I am a knight." or "I am a knave.", but you don't know which.
# B says "A said 'I am a knave'."
# B says "C is a knave."
# C says "A is a knight."
knowledge3 = And(
    Or(AKnight, AKnave),
    Or(BKnight, BKnave),
    Or(CKnight, CKnave),
    # A says either "I am a knight." or "I am a knave.", but you don't know which.
    Or(
        And(Implication(AKnight, AKnight), Implication(AKnave, Not(AKnight))),
        And(Implication(AKnight, AKnave), Implication(AKnave, Not(AKnave))),
    ),
    # B says "A said 'I am a knave'."
    Implication(BKnight, Implication(AKnight, Not(AKnight))),
    Implication(BKnight, Implication(AKnave, AKnight)),
    Implication(BKnave, Implication(AKnight, Not(Not(AKnight)))),
    Implication(BKnave, Implication(AKnave, Not(AKnight))),
    # B says "C is a knave."
    Implication(BKnight, CKnave),
    Implication(BKnave, Not(CKnave)),
    # C says "A is a knight."
    Implication(CKnight, AKnight),
    Implication(CKnave, Not(AKnight)),
)


def main():
    symbols = [AKnight, AKnave, BKnight, BKnave, CKnight, CKnave]
    puzzles = [
        ("Puzzle 0", knowledge0),
        ("Puzzle 1", knowledge1),
        ("Puzzle 2", knowledge2),
        ("Puzzle 3", knowledge3),
    ]
    for puzzle, knowledge in puzzles:
        print(puzzle)
        if len(knowledge.conjuncts) == 0:
            print("    Not yet implemented.")
        else:
            for symbol in symbols:
                if model_check(knowledge, symbol):
                    print(f"    {symbol}")


if __name__ == "__main__":
    main()