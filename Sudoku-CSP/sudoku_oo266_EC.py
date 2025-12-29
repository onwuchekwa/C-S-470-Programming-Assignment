from __future__ import print_function
import sys
import time

# Code for AI Class Sudoku Programming Assignment - EXTRA CREDIT
# Alternative CSP Formulation
# Written by Chris Archibald (modified for extra credit)
# archibald@cs.byu.edu


def student_name():
    """
    This function returns your name.  This will be used for automated grading
    """
    my_name = "Sunday Onwuchekwa Extra Credit"
    return my_name


class Variable:
    """
    Represents a variable in the alternative formulation:
    R^m_i, C^m_j, or G^m_k
    """

    def __init__(self, var_type, digit, index):
        """
        var_type: 'R', 'C', or 'G'
        digit: 1-9 (which digit this variable represents)
        index: row/column/grid index (1-9, but stored as 0-8 internally)
        """
        self.var_type = var_type
        self.digit = digit
        self.index = index  # 0-8 internally
        self.domain = list(range(1, 10))  # Possible positions (1-9)
        self.value = None

    def assign_value(self, value):
        """Assign a value to this variable"""
        self.domain = [value]
        self.value = value

    def remove_value(self, value):
        """Remove a value from domain"""
        if value in self.domain:
            self.domain.remove(value)
        if len(self.domain) == 0:
            return False
        return True

    def copy_variable(self, other):
        """Copy another variable's state"""
        self.domain = other.domain[:]
        self.value = other.value

    def __str__(self):
        return f"{self.var_type}^{self.digit}_{self.index+1}"


class SudokuAlt:
    """
    Alternative CSP formulation of Sudoku
    Variables: R^m_i, C^m_j, G^m_k (243 total variables)
    """

    def __init__(self):
        """Initialize all variables"""
        # R^m_i: column position of digit m in row i (81 variables)
        self.R = [[Variable("R", m, i) for i in range(9)] for m in range(1, 10)]

        # C^m_j: row position of digit m in column j (81 variables)
        self.C = [[Variable("C", m, j) for j in range(9)] for m in range(1, 10)]

        # G^m_k: cell position of digit m in grid k (81 variables)
        self.G = [[Variable("G", m, k) for k in range(9)] for m in range(1, 10)]

    def copy_puzzle(self, other):
        """Copy all variables from another puzzle"""
        for m in range(1, 10):
            for i in range(9):
                self.R[m - 1][i].copy_variable(other.R[m - 1][i])
                self.C[m - 1][i].copy_variable(other.C[m - 1][i])
                self.G[m - 1][i].copy_variable(other.G[m - 1][i])

    def to_string(self):
        """Convert to standard Sudoku string format"""
        grid = [["." for _ in range(9)] for _ in range(9)]

        # Use R variables to reconstruct grid
        for m in range(1, 10):
            for i in range(9):
                if self.R[m - 1][i].value is not None:
                    j = self.R[m - 1][i].value - 1
                    grid[i][j] = str(m)

        return "".join("".join(row) for row in grid)

    def print_puzzle(self):
        """Display puzzle in human-readable format"""
        output = self.to_string()
        for r in range(9):
            if (r % 3) == 0 and r > 0:
                print("")
            for c in range(9):
                if (c % 3) == 0 and c > 0:
                    print(" ", end="")
                idx = r * 9 + c
                print(output[idx], end="")
            print("")

    def is_solved(self):
        """Check if all variables are assigned"""
        for m in range(1, 10):
            for i in range(9):
                if (
                    self.R[m - 1][i].value is None
                    or self.C[m - 1][i].value is None
                    or self.G[m - 1][i].value is None
                ):
                    return False
        return True

    def row_col_to_grid_cell(self, row, col):
        """Convert (row, col) to (grid, cell) indices"""
        grid = 3 * (row // 3) + (col // 3)
        cell = 3 * (row % 3) + (col % 3)
        return grid, cell

    def grid_cell_to_row_col(self, grid, cell):
        """Convert (grid, cell) to (row, col) indices"""
        base_row = 3 * (grid // 3)
        base_col = 3 * (grid % 3)
        row = base_row + (cell // 3)
        col = base_col + (cell % 3)
        return row, col

    def input_puzzle(self, puzzle_string):
        """Initialize puzzle from string format"""
        idx = 0
        for row in range(9):
            for col in range(9):
                if puzzle_string[idx] != ".":
                    digit = int(puzzle_string[idx])

                    # Assign R^digit_row = col+1
                    self.R[digit - 1][row].assign_value(col + 1)

                    # Assign C^digit_col = row+1
                    self.C[digit - 1][col].assign_value(row + 1)

                    # Assign G^digit_grid = cell+1
                    grid, cell = self.row_col_to_grid_cell(row, col)
                    self.G[digit - 1][grid].assign_value(cell + 1)

                    # Forward check
                    success = self.forward_check_all(digit, row, col)
                    if not success:
                        print("Contradiction in Puzzle! Invalid input. Exiting")
                        sys.exit()
                idx += 1

    def forward_check_all(self, digit, row, col):
        """Forward check after assigning digit at (row, col)"""
        grid, cell = self.row_col_to_grid_cell(row, col)

        # Remove col+1 from all other R^m_row variables
        for m in range(1, 10):
            if m != digit:
                if not self.R[m - 1][row].remove_value(col + 1):
                    return False

        # Remove row+1 from all other C^m_col variables
        for m in range(1, 10):
            if m != digit:
                if not self.C[m - 1][col].remove_value(row + 1):
                    return False

        # Remove cell+1 from all other G^m_grid variables
        for m in range(1, 10):
            if m != digit:
                if not self.G[m - 1][grid].remove_value(cell + 1):
                    return False

        return True

    def forward_check(self, var, value, mode="remove"):
        """Forward check for assigning value to var"""
        count = 0

        if var.var_type == "R":
            # R^m_i = j means digit m at row i, column j
            digit = var.digit
            row = var.index
            col = value - 1
            grid, cell = self.row_col_to_grid_cell(row, col)

            # Constraint 1: All R^m'_i where m' != m must have different values
            for m in range(1, 10):
                if m != digit and self.R[m - 1][row].value is None:
                    if mode == "remove":
                        if not self.R[m - 1][row].remove_value(value):
                            return False
                    elif mode == "count":
                        if value in self.R[m - 1][row].domain:
                            count += 1

            # Constraint 2: C^m_j = i
            if self.C[digit - 1][col].value is None:
                if mode == "remove":
                    if not self.C[digit - 1][col].remove_value(row + 1):
                        return False
                elif mode == "count":
                    if (row + 1) in self.C[digit - 1][col].domain:
                        count += 1

            # Constraint 3: G^m_k = c
            if self.G[digit - 1][grid].value is None:
                if mode == "remove":
                    if not self.G[digit - 1][grid].remove_value(cell + 1):
                        return False
                elif mode == "count":
                    if (cell + 1) in self.G[digit - 1][grid].domain:
                        count += 1

        if mode == "remove":
            return True
        else:
            return count


def get_unassigned_variables(puzzle):
    """Get all unassigned variables"""
    unassigned = []
    for m in range(1, 10):
        for i in range(9):
            if puzzle.R[m - 1][i].value is None:
                unassigned.append(("R", m, i))
            if puzzle.C[m - 1][i].value is None:
                unassigned.append(("C", m, i))
            if puzzle.G[m - 1][i].value is None:
                unassigned.append(("G", m, i))
    return unassigned


def mrv(puzzle, unassigned):
    """Minimum remaining values heuristic"""
    min_domain_size = 10
    mrv_list = []

    for var_type, digit, idx in unassigned:
        if var_type == "R":
            var = puzzle.R[digit - 1][idx]
        elif var_type == "C":
            var = puzzle.C[digit - 1][idx]
        else:
            var = puzzle.G[digit - 1][idx]

        domain_size = len(var.domain)
        if domain_size < min_domain_size:
            min_domain_size = domain_size
            mrv_list = [(var_type, digit, idx)]
        elif domain_size == min_domain_size:
            mrv_list.append((var_type, digit, idx))

    return mrv_list


def select_variable(puzzle):
    """Select next variable using MRV"""
    unassigned = get_unassigned_variables(puzzle)
    if not unassigned:
        return None

    mrv_vars = mrv(puzzle, unassigned)
    return mrv_vars[0]


def order_values(puzzle, var_info):
    """Order values for variable"""
    var_type, digit, idx = var_info

    if var_type == "R":
        var = puzzle.R[digit - 1][idx]
    elif var_type == "C":
        var = puzzle.C[digit - 1][idx]
    else:
        var = puzzle.G[digit - 1][idx]

    return var.domain[:]


def backtracking_search(puzzle):
    """Backtracking search with forward checking"""
    if puzzle.is_solved():
        return puzzle

    var_info = select_variable(puzzle)
    if var_info is None:
        return None

    var_type, digit, idx = var_info

    if var_type == "R":
        var = puzzle.R[digit - 1][idx]
    elif var_type == "C":
        var = puzzle.C[digit - 1][idx]
    else:
        var = puzzle.G[digit - 1][idx]

    ordered_values = order_values(puzzle, var_info)

    for value in ordered_values:
        copy_puzzle = SudokuAlt()
        copy_puzzle.copy_puzzle(puzzle)

        if var_type == "R":
            copy_var = copy_puzzle.R[digit - 1][idx]
        elif var_type == "C":
            copy_var = copy_puzzle.C[digit - 1][idx]
        else:
            copy_var = copy_puzzle.G[digit - 1][idx]

        copy_var.assign_value(value)

        success = copy_puzzle.forward_check(copy_var, value, mode="remove")

        if not success:
            continue

        result = backtracking_search(copy_puzzle)

        if result is not None:
            return result

    return None


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("USAGE: python sudoku_oo266_EC.py PUZZLE_FILE.txt")
    else:
        print("Searching for solutions to puzzles from file: ", sys.argv[1])

        pf = open(sys.argv[1], "r")
        max_to_solve = 10
        num_solved = 0
        start_time = time.perf_counter()

        for ps in pf.readlines():
            print("\nSearching to find solution to following puzzle:", ps)

            p = SudokuAlt()
            p.input_puzzle(ps.rstrip())
            p.print_puzzle()

            success_p = backtracking_search(p)

            if success_p:
                print("\n Successfully solved puzzle!  Here is solution:\n")
                success_p.print_puzzle()
                num_solved += 1
            else:
                print("\n!! Unable to solve puzzle !!\n")
                break

            if num_solved > max_to_solve:
                break

        end_time = time.perf_counter()
        pf.close()

        print(
            "\n**************\nSolved",
            num_solved,
            "puzzles in",
            end_time - start_time,
            " seconds. ",
        )

        average_time = 0
        if num_solved > 0:
            average_time = (end_time - start_time) / float(num_solved)
        print(" Average Solve Time = ", average_time, " seconds")
