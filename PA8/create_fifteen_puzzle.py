from __future__ import print_function
from queue import Queue
import sys
import random
from fifteen import Puzzle, SearchNode
from types import SimpleNamespace

# Global options for SearchNode
options = SimpleNamespace(type="a", function="md", search="bfs")


def breadth_first(depth, pq, visited, of, maxnum):
    num_saved = 0
    while not pq.empty():
        cur_node = pq.get()
        visited[cur_node.puzzle.id()] = True

        if cur_node.cost > depth:
            # Write puzzle as a single 16-digit string
            of.write("".join(str(x) for x in cur_node.puzzle.state) + "\n")
            num_saved += 1
        elif cur_node.cost < 40:
            moves = cur_node.puzzle.get_moves()
            random.shuffle(moves)
            for m in moves:
                np = Puzzle(cur_node.puzzle.state[:])
                np.do_move(m)
                if np.id() not in visited:
                    # Use the global options instead of cur_node.options
                    new_node = SearchNode(
                        cur_node.cost + 1, np, cur_node.path + m, options
                    )
                    pq.put(new_node)
        if num_saved == maxnum:
            break
    print("Done creating puzzles. Created", num_saved)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python create_fifteen_puzzle.py fifteen.txt")
        sys.exit()

    of = open(sys.argv[1], "w")

    # Parameters
    max_number_per_gen = 50
    min_solution_depth = 5
    max_solution_depth = 15
    num_gens = 5

    for i in range(num_gens):
        depth = random.randint(min_solution_depth, max_solution_depth)
        print("Creating 15-puzzles of minimum solution length:", depth)
        a = list(range(16))
        p = Puzzle(a)
        s = SearchNode(0, p, "", options)
        visited = dict()
        pq = Queue()
        pq.put(s)
        breadth_first(depth, pq, visited, of, max_number_per_gen)

    of.close()

    # Remove duplicates
    with open(sys.argv[1], "r") as pf:
        puzzles = list(dict.fromkeys(pf.read().splitlines()))  # preserves order

    print("Original puzzles created:", len(puzzles))
    with open(sys.argv[1], "w") as of:
        for p in puzzles:
            of.write(p + "\n")

    print("After duplicate removal:", len(puzzles))
