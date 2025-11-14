import nltk
import sys

TERMINALS = """
Adj -> "country" | "dreadful" | "enigmatical" | "little" | "moist" | "red"
Adv -> "down" | "here" | "never"
Conj -> "and" | "until"
Det -> "a" | "an" | "his" | "my" | "the"
N -> "armchair" | "companion" | "day" | "door" | "hand" | "he" | "himself"
N -> "holmes" | "home" | "i" | "mess" | "paint" | "palm" | "pipe" | "she"
N -> "smile" | "thursday" | "walk" | "we" | "word"
P -> "at" | "before" | "in" | "of" | "on" | "to"
V -> "arrived" | "came" | "chuckled" | "had" | "lit" | "said" | "sat"
V -> "smiled" | "tell" | "were"
"""

NONTERMINALS = """
S -> NP VP | NP VP NP | NP VP NP NP | NP VP NP NP NP
S -> NP VP NP Conj NP VP
S -> NP VP NP Conj NP VP NP
S -> NP VP Conj VP NP
S -> NP VP NP NP Conj VP NP NP
S -> NP VP NP Conj NP VP NP VP
S -> NP VP NP NP NP
NP -> N | Det NP | Adj NP | Det NP | Det Adj NP | P NP | P Det NP
VP -> V | Adv V | V Adv | V | Adv
"""

grammar = nltk.CFG.fromstring(NONTERMINALS + TERMINALS)
parser = nltk.ChartParser(grammar)

nltk.download("punkt_tab")


def main():

    # If filename specified, read sentence from file
    if len(sys.argv) == 2:
        with open(sys.argv[1]) as f:
            s = f.read()

    # Otherwise, get sentence as input
    else:
        s = input("Sentence: ")

    # Convert input into list of words
    s = preprocess(s)

    # Attempt to parse sentence
    try:
        trees = list(parser.parse(s))
    except ValueError as e:
        print(e)
        return
    if not trees:
        print("Could not parse sentence.")
        return

    # Print each tree with noun phrase chunks
    for tree in trees:
        tree.pretty_print()

        print("Noun Phrase Chunks")
        for np in np_chunk(tree):
            print(" ".join(np.flatten()))


def preprocess(sentence):
    """
    Convert `sentence` to a list of its words.
    Pre-process sentence by converting all characters to lowercase
    and removing any word that does not contain at least one alphabetic
    character.
    """
    tokens = nltk.word_tokenize(sentence)
    # remove words that don't contain at least one alphabetic character
    tokens = [
        token.lower() for token in tokens if any(map(lambda x: x.isalpha(), token))
    ]
    return tokens


def np_chunk(tree):
    """
    Return a list of all noun phrase chunks in the sentence tree.
    A noun phrase chunk is defined as any subtree of the sentence
    whose label is "NP" that does not itself contain any other
    noun phrases as subtrees.
    """
    chunks = []

    # Base case: tree doesn't contain subtrees:
    if len(tree) == 0 or isinstance(tree, str):
        return chunks

    # if current node's label is NP and has more than just the noun as a child
    if (tree.label() == "NP") and tree.height() == 4:
        chunks.append(tree)
    # if just the noun
    elif tree.label() == "NP" and tree.height() == 3:
        chunks.append(tree)
    else:
        # recursive call for the subtrees
        for subtree in tree:
            chunks += np_chunk(subtree)

    return chunks


if __name__ == "__main__":
    main()
