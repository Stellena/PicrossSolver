import time
import functools

@functools.lru_cache(maxsize=4096)
def _get_line_possibilities_cached(hints: tuple, length: int, current_line: tuple) -> tuple:
    possibilities = []
    
    def backtrack(hint_idx, cell_idx, current_build):
        if hint_idx == len(hints):
            # Check trailing elements fit constraints
            for i in range(cell_idx, length):
                if current_line[i] == 1:
                    return
            possibilities.append(current_build + (0,) * (length - cell_idx))
            return

        needed_space = sum(hints[hint_idx:]) + len(hints[hint_idx:]) - 1
        max_start = length - needed_space
        
        for start in range(cell_idx, max_start + 1):
            # 1. Cells between cell_idx and start - 1 must be 0.
            can_be_zero = True
            for i in range(cell_idx, start):
                if current_line[i] == 1:
                    can_be_zero = False
                    break
            if not can_be_zero:
                # If a cell before the block cannot be 0, we can't shift the block further right.
                break
                
            # 2. Cells from start to start + block_len - 1 must be 1.
            block_len = hints[hint_idx]
            can_be_one = True
            for i in range(start, start + block_len):
                if current_line[i] == 0:
                    can_be_one = False
                    break
            if not can_be_one:
                continue
                
            # 3. If there are more hints, the cell at start + block_len must be 0.
            next_cell_idx = start + block_len
            if hint_idx < len(hints) - 1:
                if current_line[next_cell_idx] == 1:
                    continue
                next_cell_idx += 1
                block = (0,) * (start - cell_idx) + (1,) * block_len + (0,)
            else:
                block = (0,) * (start - cell_idx) + (1,) * block_len
                
            backtrack(hint_idx + 1, next_cell_idx, current_build + block)

    backtrack(0, 0, ())
    return tuple(possibilities)

def get_line_possibilities(hints, length, current_line):
    poss = _get_line_possibilities_cached(tuple(hints), length, tuple(current_line))
    return [list(p) for p in poss]

def run_logical_deduction(width, height, rows, cols, grid):
    changed = True
    while changed:
        changed = False
        
        # Deduce rows
        for r in range(height):
            poss = get_line_possibilities(rows[r], width, grid[r])
            if not poss:
                return False # Contradiction
            
            unknowns = [i for i, v in enumerate(grid[r]) if v == -1]
            if not unknowns:
                continue
            
            # Common cells
            for c in unknowns:
                all_filled = all(p[c] == 1 for p in poss)
                all_empty = all(p[c] == 0 for p in poss)
                if all_filled:
                    grid[r][c] = 1
                    changed = True
                elif all_empty:
                    grid[r][c] = 0
                    changed = True
                    
        # Deduce columns
        for c in range(width):
            col_state = [grid[r][c] for r in range(height)]
            poss = get_line_possibilities(cols[c], height, col_state)
            if not poss:
                return False
            
            unknowns = [r for r, v in enumerate(col_state) if v == -1]
            if not unknowns:
                continue
            
            for r in unknowns:
                all_filled = all(p[r] == 1 for p in poss)
                all_empty = all(p[r] == 0 for p in poss)
                if all_filled:
                    grid[r][c] = 1
                    changed = True
                elif all_empty:
                    grid[r][c] = 0
                    changed = True
    return True

class SolverTimeoutError(Exception):
    """Raised when the solver times out or exceeds the search limit."""
    pass

def solve_picross(width, height, rows, cols):
    # Clear the lru_cache for new run to avoid memory leak
    _get_line_possibilities_cached.cache_clear()
    
    # Grid size validation
    if not (5 <= width <= 20) or not (5 <= height <= 20):
        return {"status": "unsolved", "error": "Grid width and height must be between 5 and 20."}

    # Basic validation
    if not rows or not cols or len(rows) != height or len(cols) != width:
        return {"status": "unsolved", "error": "Invalid board dimensions or clue lengths."}

    # Normalize hints (e.g. convert 0s to empty list, remove 0s)
    normalized_rows = [[h for h in r if h > 0] for r in rows]
    normalized_cols = [[h for h in c if h > 0] for c in cols]

    # Early consistency check
    sum_rows = sum(sum(r) for r in normalized_rows)
    sum_cols = sum(sum(c) for c in normalized_cols)
    if sum_rows != sum_cols:
        return {"status": "unsolved", "error": "Row clues sum and column clues sum do not match."}

    grid = [[-1 for _ in range(width)] for _ in range(height)]
    
    # 1. Logical Deduction
    if not run_logical_deduction(width, height, normalized_rows, normalized_cols, grid):
        return {"status": "unsolved", "error": "Contradiction found during logical deduction."}
    
    unresolved = sum(row.count(-1) for row in grid)
    if unresolved == 0:
        return {"status": "solved", "solution": grid}
    
    # Complexity check: Abort if too many unresolved cells remain before DFS
    if unresolved > 40:
        return {"status": "unsolved", "error": f"Board is too complex ({unresolved} unresolved cells remaining after logical phase)."}

    # 2. Bounded DFS Backtracking
    start_time = time.time()
    visit_count = 0
    solutions = []
    
    # Precompute row and column constraint scores
    row_scores = [sum(r) + len(r) for r in normalized_rows]
    col_scores = [sum(c) + len(c) for c in normalized_cols]

    def dfs(state):
        nonlocal visit_count
        visit_count += 1
        if visit_count > 10000 or ((visit_count % 100 == 0 or visit_count == 1) and (time.time() - start_time) > 1.5):
            raise SolverTimeoutError("Solving timed out or search limit exceeded.")

        # Find cell with the most constrained clues (maximizing hint clues or length)
        best_cell = None
        max_constraint = -1
        for r in range(height):
            for c in range(width):
                if state[r][c] == -1:
                    # Heuristic: Choose the most constrained cell first (maximizing hint clues or length)
                    constraint_score = row_scores[r] + col_scores[c]
                    if constraint_score > max_constraint:
                        max_constraint = constraint_score
                        best_cell = (r, c)
        
        if not best_cell:
            solutions.append([row[:] for row in state])
            return True

        r, c = best_cell
        for val in [1, 0]:
            next_state = [row[:] for row in state]
            next_state[r][c] = val
            if run_logical_deduction(width, height, normalized_rows, normalized_cols, next_state):
                if dfs(next_state):
                    return True
        return False

    try:
        success = dfs(grid)
        if success and solutions:
            return {"status": "solved", "solution": solutions[0]}
        return {"status": "unsolved", "error": "Puzzle has no valid solutions or is contradictory."}
    except SolverTimeoutError as e:
        return {"status": "unsolved", "error": str(e)}
