import sys

from crossword import *


class CrosswordCreator:

    def __init__(self, crossword):
        """
        Create new CSP crossword generate.
        """
        self.crossword = crossword
        self.domains = {
            var: self.crossword.words.copy() for var in self.crossword.variables
        }

    def letter_grid(self, assignment):
        """
        Return 2D array representing a given assignment.
        """
        letters = [
            [None for _ in range(self.crossword.width)]
            for _ in range(self.crossword.height)
        ]
        for variable, word in assignment.items():
            direction = variable.direction
            for k in range(len(word)):
                i = variable.i + (k if direction == Variable.DOWN else 0)
                j = variable.j + (k if direction == Variable.ACROSS else 0)
                letters[i][j] = word[k]
        return letters

    def print(self, assignment):
        """
        Print crossword assignment to the terminal.
        """
        letters = self.letter_grid(assignment)
        for i in range(self.crossword.height):
            for j in range(self.crossword.width):
                if self.crossword.structure[i][j]:
                    print(letters[i][j] or " ", end="")
                else:
                    print("█", end="")
            print()

    def save(self, assignment, filename):
        """
        Save crossword assignment to an image file.
        """
        from PIL import Image, ImageDraw, ImageFont

        cell_size = 100
        cell_border = 2
        interior_size = cell_size - 2 * cell_border
        letters = self.letter_grid(assignment)

        # Create a blank canvas
        img = Image.new(
            "RGBA",
            (self.crossword.width * cell_size, self.crossword.height * cell_size),
            "black",
        )
        font = ImageFont.truetype("assets/fonts/OpenSans-Regular.ttf", 80)
        draw = ImageDraw.Draw(img)

        for i in range(self.crossword.height):
            for j in range(self.crossword.width):

                rect = [
                    (j * cell_size + cell_border, i * cell_size + cell_border),
                    (
                        (j + 1) * cell_size - cell_border,
                        (i + 1) * cell_size - cell_border,
                    ),
                ]
                if self.crossword.structure[i][j]:
                    draw.rectangle(rect, fill="white")
                    if letters[i][j]:
                        _, _, w, h = draw.textbbox((0, 0), letters[i][j], font=font)
                        draw.text(
                            (
                                rect[0][0] + ((interior_size - w) / 2),
                                rect[0][1] + ((interior_size - h) / 2) - 10,
                            ),
                            letters[i][j],
                            fill="black",
                            font=font,
                        )

        img.save(filename)

    def solve(self):
        """
        Enforce node and arc consistency, and then solve the CSP.
        """
        self.enforce_node_consistency()
        self.ac3()
        return self.backtrack(dict())

    def enforce_node_consistency(self):
        """
        Update `self.domains` such that each variable is node-consistent.
        (Remove any values that are inconsistent with a variable's unary
         constraints; in this case, the length of the word.)
        """
        # Clean up the domains with the unary constraints --> remove all the words that are of wrongth length
        for variable in self.domains:
            self.domains[variable] = {
                word for word in self.domains[variable] if len(word) == variable.length
            }

        return None

    def revise(self, x, y):
        """
        Make variable `x` arc consistent with variable `y`.
        To do so, remove values from `self.domains[x]` for which there is no
        possible corresponding value for `y` in `self.domains[y]`.

        Return True if a revision was made to the domain of `x`; return
        False if no revision was made.
        """
        revised = False

        # Filter overlaps to only relevant overlaps, no duplicates
        # Overlaps contains both permutations, so just use the one where x is the first and y the second
        # There can always only be one overlap between 2 Words
        overlaps = self.crossword.overlaps
        overlaps = list({v for k, v in overlaps.items() if x == k[0] and y == k[1]})[0]

        if overlaps == None:
            return revised

        for v in self.domains[x]:
            if all([v[overlaps[0]] != w[overlaps[1]] for w in self.domains[y]]):
                # remove the word v from xs domain
                self.domains[x] = {word for word in self.domains[x] if word != v}
                revised = True
        return revised

    def ac3(self, arcs=None):
        """
        Update `self.domains` such that each variable is arc consistent.
        If `arcs` is None, begin with initial list of all arcs in the problem.
        Otherwise, use `arcs` as the initial list of arcs to make consistent.

        Return True if arc consistency is enforced and no domains are empty;
        return False if one or more domains end up empty.
        """
        # Initialize the queue
        if arcs == None:
            arcs = {k for k, v in self.crossword.overlaps.items() if v != None}
        while len(arcs) > 0:
            # remove and revise first element from the q
            (x, y) = arcs.pop()
            if self.revise(x, y):
                if len(self.domains[x]) == 0:
                    return False
                for z in self.crossword.neighbors(x) - set(self.domains[y]):
                    arcs |= {(z, x)}

        return True

    def assignment_complete(self, assignment):
        """
        Return True if `assignment` is complete (i.e., assigns a value to each
        crossword variable); return False otherwise.
        """
        # If the domain of each variable is 1 then the assignment is complete
        if assignment.keys() == self.crossword.variables:
            return True
        return False

    def consistent(self, assignment: dict):
        """
        Return True if `assignment` is consistent (i.e., words fit in crossword
        puzzle without conflicting characters); return False otherwise.
        """

        for k, word in assignment.items():
            # assigned word has the right length
            if len(word) != k.length:
                return False
            # no conflits with neigboring variables --> check that letters are the same
            neighbors = self.crossword.neighbors(k)
            neighbors = [neighbor for neighbor in neighbors if neighbor in assignment]
            for neighbor in neighbors:
                overlap = self.crossword.overlaps[k, neighbor]
                if word[overlap[0]] != assignment[neighbor][overlap[1]]:
                    return False
        # every word is used only once
        if len(assignment.values()) != len(set(assignment.values())):
            return False

        return True

    def order_domain_values(self, var: Variable, assignment):
        """
        Return a list of values in the domain of `var`, in order by
        the number of values they rule out for neighboring variables.
        The first value in the list, for example, should be the one
        that rules out the fewest values among the neighbors of `var`.
        """
        neighbors = self.crossword.neighbors(var)

        # Initialize the heurestic as empty list
        h = []
        for var_word in self.domains[var]:
            n = 0
            for neighbor in neighbors:
                # only look at the neighbors that haven't been assigned yet
                if neighbor not in assignment:
                    overlap = self.crossword.overlaps[var, neighbor]
                    # A word is being ruled out if it can't overlap with the var_word
                    for neighbor_word in self.domains[neighbor]:
                        if var_word[overlap[0]] != neighbor_word[overlap[1]]:
                            n += 1
            h += [(var_word, n)]
        # Sort the list by heurestic in ascending order of words being ruled out
        h.sort(key=lambda x: x[1])
        h = [x[0] for x in h]
        return h

    def select_unassigned_variable(self, assignment):
        """
        Return an unassigned variable not already part of `assignment`.
        Choose the variable with the minimum number of remaining values
        in its domain. If there is a tie, choose the variable with the highest
        degree. If there is a tie, any of the tied variables are acceptable
        return values.
        """
        # Choose variable with fewest number of remaining values in its domain
        # TODO: If tie, then hoose whichever has the largest degree (most neighbors)
        best_variable = None
        for variable, words in self.domains.items():
            if variable not in assignment:
                domain_size = len(words)
                n_neighbors = len(self.crossword.neighbors(variable))
                change = False
                # Initialize
                if not best_variable:
                    change = True
                # Minimum remaining value heuristic
                # -> Select value with the smallest domain
                elif domain_size < best_domain_size:
                    change = True
                # Degree heuristic
                # -> Select value with most neighbors
                elif domain_size == best_domain_size and n_neighbors < best_n_neighbors:
                    change = True

                if change:
                    best_variable = variable
                    best_domain_size = domain_size
                    best_n_neighbors = n_neighbors

        return best_variable

    def backtrack(self, assignment):
        """
        Using Backtracking Search, take as input a partial assignment for the
        crossword and return a complete assignment if possible to do so.

        `assignment` is a mapping from variables (keys) to words (values).

        If no assignment is possible, return None.
        """
        print(assignment)
        print(self.assignment_complete(assignment))
        if self.assignment_complete(assignment):
            return assignment
        var = self.select_unassigned_variable(assignment)

        for value in self.order_domain_values(var, assignment):
            if self.consistent(assignment):
                assignment[var] = value
                result = self.backtrack(assignment)
                if result != False:
                    return result
                assignment.pop(var)

        return None


def main():

    # Check usage
    if len(sys.argv) not in [3, 4]:
        sys.exit("Usage: python generate.py structure words [output]")

    # Parse command-line arguments
    structure = sys.argv[1]
    words = sys.argv[2]
    output = sys.argv[3] if len(sys.argv) == 4 else None

    # Generate crossword
    crossword = Crossword(structure, words)
    creator = CrosswordCreator(crossword)
    assignment = creator.solve()

    # Print result
    if assignment is None:
        print("No solution.")
    else:
        creator.print(assignment)
        if output:
            creator.save(assignment, output)


if __name__ == "__main__":
    main()
