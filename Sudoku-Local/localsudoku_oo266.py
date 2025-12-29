from __future__ import print_function
import sys
import time
import random

# Code for AI Class Local Sudoku Programming Assignment
# Written by Chris Archibald
# archibald@cs.byu.edu
# Last Updated January 30, 2020


def student_name():
    """
    This function returns your name.  This will be used for automated grading
    """

    # MODIFY THIS TO RETURN YOUR NAME

    # Change to be your name
    return "Sunday Onwuchekwa"


class LCell:
    """
    This class represents a variable corresponding to an
    individual cell in the Sudoku puzzle
    If it is fixed, that means we can't change its value
    """

    def __init__(self):

        # Is this cell fixed in the input
        self.fixed = False
        # The value assigned to this variable if it has been assigned
        # None means that it hasn't been assigned
        self.value = None

    def fix_value(self, value):
        self.fixed = True
        self.value = value

    def assign_value(self, value):
        """
        Assign [value] to be this variable's value
        """
        if not self.fixed:
            self.value = value

    def copy_cell(self, other):
        """
        Set the value of this cell to that of the input other cell
        """
        self.fixed = other.fixed
        self.value = other.value


class LSudoku:
    """
    This class contains all of the cells for an entire Sudoku puzzle
    """

    def __init__(self):
        """
        Initialize this puzzle by creating all of the cells (initially empty)
        """
        self.cells = [[LCell() for j in range(9)] for i in range(9)]

    def copy_puzzle(self, other):
        """
        Set all of this puzzle's cells to be the same as the other puzzle (input to function)
        """
        [
            [self.cells[j][i].copy_cell(other.cells[j][i]) for j in range(9)]
            for i in range(9)
        ]

    def to_string(self):
        """
        Return a single string representation of the puzzle. For storage purposes
        """
        output_string = ""
        for r in range(9):
            for c in range(9):
                if self.cells[r][c].value:
                    output_string += str(self.cells[r][c].value)
                else:
                    output_string += "."
        return output_string

    def print_puzzle(self):
        """
        Display the puzzle to the output, in human readable form
        """
        for r in range(9):
            if (r % 3) == 0 and r > 0:
                print("")
            for c in range(9):
                if (c % 3) == 0 and c > 0:
                    print(" ", end="")
                if self.cells[r][c].value is None:
                    print(".", end="")
                else:
                    print(self.cells[r][c].value, end="")
            print("")

    def objective(self):
        """
        Return objective score for this puzzle, which
        is the number of conflicts between cells
        A solution will have 0
        """
        conflicts = 0
        for r in range(9):
            for c in range(9):
                conflicts += self.count_conflicts(r, c)

        return conflicts

    def count_conflicts(self, row, column):
        """
        This counts the number of conflicts that the cell at row, column is
        involved in.
        """
        value = self.cells[row][column].value
        grid, cell = self.get_grid_cell(row, column)

        conflicts = 0
        # Check all the other rows in this column
        for other_row in range(row + 1, 9):
            if self.cells[other_row][column].value == value:
                conflicts += 1

        # Check all the other columns in this row
        for other_column in range(column + 1, 9):
            if self.cells[row][other_column].value == value:
                conflicts += 1

        # Check all the other cells in this grid
        for other_cell in range(cell + 1, 9):
            r, c = self.get_row_column(grid, other_cell)
            if self.cells[r][c].value == value:
                conflicts += 1

        return conflicts

    def input_puzzle(self, puzzle_string):
        """
        Initialize this puzzle to match the starting state specified by [puzzle string]
        This is done by assigning all of the cells to be their given value (if specified)
        Then forward-checking is performed for every variable assingment that has been made
        """
        # Cycle through the puzzle and assign all the cells that are given in the input string
        r = 0
        c = 0
        for v in puzzle_string:
            if v != ".":
                self.cells[r][c].fix_value(int(v))
            c += 1
            if c > 8:
                c = 0
                r += 1

    def get_row_column(self, grid, cell):
        """
        Return the row and column indices for a given [grid] and [cell] location
        """
        base_r = 3 * int(grid / 3)
        base_c = 3 * (grid % 3)
        off_r = int(cell / 3)
        off_c = cell % 3
        return base_r + off_r, base_c + off_c

    def get_grid_cell(self, row, column):
        """
        Return the grid and cell indices for a given [row] and [column] location
        """
        grid = 3 * int(row / 3) + int(column / 3)
        base_r = 3 * int(grid / 3)
        base_c = 3 * (grid % 3)
        off_r = row - base_r
        off_c = column - base_c
        cell = 3 * int(off_r) + int(off_c)
        return grid, cell


# Other functions (not in Sudoku class)
# When [puzzle] is an input
# it is an object of the Sudoku puzzle class [Sudoku]
def initialize_puzzle(puzzle):
    """
    Initialize the puzzle by filling in missing values in each 3x3 grid
    with unused numbers from that grid. This gives us a complete puzzle
    where only row and column constraints might be violated.
    """
    for grid_num in range(9):
        # Find all fixed values in this grid
        fixed_values = set()
        unfixed_cells = []

        for cell_num in range(9):
            r, c = puzzle.get_row_column(grid_num, cell_num)
            if puzzle.cells[r][c].fixed:
                fixed_values.add(puzzle.cells[r][c].value)
            else:
                unfixed_cells.append((r, c))

        # Get the list of values that are not used in this grid
        available = [v for v in range(1, 10) if v not in fixed_values]
        random.shuffle(available)

        # Assign the available values to the unfixed cells
        for i, (r, c) in enumerate(unfixed_cells):
            puzzle.cells[r][c].assign_value(available[i])


def get_grid_conflicts(puzzle, grid_num):
    """
    Calculate total conflicts in a specific 3x3 grid
    """
    conflicts = 0
    for cell_num in range(9):
        r, c = puzzle.get_row_column(grid_num, cell_num)
        conflicts += puzzle.count_conflicts(r, c)
    return conflicts


def find_best_swap_in_grid(puzzle, grid_num):
    """
    Find the best swap of two unfixed cells within a grid that reduces conflicts.
    Returns (row1, col1, row2, col2, improvement) or None if no improvement found.
    """
    # Get all unfixed cells in this grid
    unfixed_cells = []

    for cell_num in range(9):
        r, c = puzzle.get_row_column(grid_num, cell_num)
        if not puzzle.cells[r][c].fixed:
            unfixed_cells.append((r, c))

    if len(unfixed_cells) < 2:
        return None  # Not enough unfixed cells to swap

    best_swap = None
    best_improvement = 0

    # Try all pairs of unfixed cells
    for i in range(len(unfixed_cells)):
        r1, c1 = unfixed_cells[i]
        for j in range(i + 1, len(unfixed_cells)):
            r2, c2 = unfixed_cells[j]

            # Calculate current conflicts
            current_conflicts = puzzle.count_conflicts(r1, c1) + puzzle.count_conflicts(
                r2, c2
            )

            # Swap the values
            val1, val2 = puzzle.cells[r1][c1].value, puzzle.cells[r2][c2].value
            puzzle.cells[r1][c1].assign_value(val2)
            puzzle.cells[r2][c2].assign_value(val1)

            # Calculate new conflicts
            new_conflicts = puzzle.count_conflicts(r1, c1) + puzzle.count_conflicts(
                r2, c2
            )
            improvement = current_conflicts - new_conflicts

            # Swap back
            puzzle.cells[r1][c1].assign_value(val1)
            puzzle.cells[r2][c2].assign_value(val2)

            # Check if this is the best improvement
            if improvement > best_improvement:
                best_improvement = improvement
                best_swap = (r1, c1, r2, c2, improvement)

    return best_swap


def local_search(puzzle):
    # Solve the puzzle using local search techniques

    # YOUR CODE HERE
    max_restarts = 1000
    max_iterations = 10000
    
    for restart in range(max_restarts):
        # Initialize the puzzle with random values in each grid
        initialize_puzzle(puzzle)
        
        # Track the best solution found in this restart
        best_conflicts = puzzle.objective()
        
        if best_conflicts == 0:
            return puzzle  # Solved
        
        for iteration in range(max_iterations):
            current_conflicts = puzzle.objective()
            
            # Found a solution
            if current_conflicts == 0:
                return puzzle
            
            # Find the grid with the most conflicts
            grid_conflicts = [(get_grid_conflicts(puzzle, g), g) for g in range(9)]
            grid_conflicts.sort(reverse=True)
            
            # Try to improve by swapping in the most conflicted grid
            improved = False
            for _, grid_num in grid_conflicts:
                if get_grid_conflicts(puzzle, grid_num) == 0:
                    continue
                
                # Find the best swap in this grid
                best_swap = find_best_swap_in_grid(puzzle, grid_num)
                
                if best_swap:
                    r1, c1, r2, c2, improvement = best_swap
                    
                   # Make the swap if it improves or maintains the situation
                    if improvement >= 0:
                        val1 = puzzle.cells[r1][c1].value
                        val2 = puzzle.cells[r2][c2].value
                        puzzle.cells[r1][c1].assign_value(val2)
                        puzzle.cells[r2][c2].assign_value(val1)
                        improved = True
                        break  # Exit to re-evaluate conflicts
                    
            if not improved:
                for _, grid_num in grid_conflicts:
                    if get_grid_conflicts(puzzle, grid_num) == 0:
                        # Get all unfixed cells in this grid
                        unfixed_cells = []
                        for cell_num in range(9):
                            r, c = puzzle.get_row_column(grid_num, cell_num)
                            if not puzzle.cells[r][c].fixed:
                                unfixed_cells.append((r, c))
                                
                        if len(unfixed_cells) >= 2:
                            # Randomly swap two unfixed cells
                            (r1, c1), (r2, c2) = random.sample(unfixed_cells, 2)
                            val1 = puzzle.cells[r1][c1].value
                            val2 = puzzle.cells[r2][c2].value
                            puzzle.cells[r1][c1].assign_value(val2)
                            puzzle.cells[r2][c2].assign_value(val1)
                            break  # Exit to re-evaluate conflicts

    # Didn't solve the puzzle
    return None


if __name__ == "__main__":

    # Check the input arguments (should just be the puzzle file)
    if len(sys.argv) != 2:
        print("USAGE: python pa2.py PUZZLE_FILE.txt")
    else:
        print("Searching for solutions to puzzles from file: ", sys.argv[1])

        # Open puzzle file
        pf = open(sys.argv[1], "r")

        # Variable to keep track of the difficulty of puzzle solved
        difficulty = 1

        # Start time for solving
        start_time = time.time()

        # Each puzzle takes up a single line in the file
        for ps in pf.readlines():
            print(
                "\nSearching to find solution to following puzzle at level",
                difficulty,
                ":",
                ps,
            )

            # Create a new puzzle to solve
            p = LSudoku()

            # Initialize the puzzle to match the file
            p.input_puzzle(ps.rstrip())

            # Display the puzzle (before it has been solved)
            p.print_puzzle()

            # Solve the puzzle
            success_p = local_search(p)

            # If the puzzle was solved (success_p is the puzzle, None if no solution)
            if success_p:
                print("\n Successfully solved puzzle!  Here is solution:\n")

                # Display the solution to the puzzle
                success_p.print_puzzle()
                difficulty += 1
                # Update the statistics

            else:
                print("\n!! Unable to solve puzzle !!\n")
                break

        # Record end time
        end_time = time.time()

        # Close the puzzle file
        pf.close()

        # Print Statistics
        print(
            "\n**************\nSolved puzzles up to difficulty",
            difficulty,
            "in",
            end_time - start_time,
            " seconds. ",
        )

        # Compute and display average solve time
        average_time = 0
        if difficulty > 1:
            average_time = (end_time - start_time) / float(difficulty - 1)
        print("  Average Solve Time = ", average_time, " seconds")
