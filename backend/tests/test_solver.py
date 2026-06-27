import pytest
from solver import solve_picross

def test_solve_simple_5x5():
    # Heart shape
    rows = [[1, 1], [4], [4], [2], [1]]
    cols = [[2], [4], [4], [3], [0]]
    result = solve_picross(5, 5, rows, cols)
    assert result["status"] == "solved"
    expected = [
        [0, 1, 0, 1, 0],
        [1, 1, 1, 1, 0],
        [1, 1, 1, 1, 0],
        [0, 1, 1, 0, 0],
        [0, 0, 1, 0, 0]
    ]
    assert result["solution"] == expected

def test_solve_too_complex():
    # Blank 10x10 with 40+ unresolved spaces (using ambiguous hints [1] to keep all 100 cells unresolved)
    rows = [[1]] * 10
    cols = [[1]] * 10
    result = solve_picross(10, 10, rows, cols)
    assert result["status"] == "unsolved"
    assert "too complex" in result["error"].lower()

def test_solve_contradiction():
    # Contradictory clues: row requires 3 cells in a 3-wide board, but col requires 0 cells.
    rows = [[3]]
    cols = [[0], [0], [0]]
    result = solve_picross(3, 1, rows, cols)
    assert result["status"] == "unsolved"
    assert "contradiction" in result["error"].lower() or "no valid solutions" in result["error"].lower()

def test_solve_needs_dfs():
    # A simple 3x3 puzzle with multiple possibilities where logical deduction alone might not resolve all cells,
    # but DFS should resolve it.
    # Let's design a 3x3 puzzle:
    # 1 0 1
    # 0 1 0
    # 1 0 1
    # Rows: [1, 1], [1], [1, 1]
    # Cols: [1, 1], [1], [1, 1]
    # In this case:
    # Row 0: [1, 1] -> possibilities: [1, 0, 1] (only one possibility since len=3, sum(hints)+len-1 = 1+1+2-1 = 3).
    # Oh! [1, 0, 1] has length 3 and sum of hints is 2. So it's uniquely determined by logical deduction.
    # Let's find one that has multiple possibilities but can be resolved. Or a puzzle with multiple solutions where it returns the first one.
    # Let's say:
    # Rows: [1], [1], [1]
    # Cols: [1], [1], [1]
    # This has multiple solutions (e.g. diagonal:
    # 1 0 0
    # 0 1 0
    # 0 0 1
    # or others).
    # Since it is a 3x3, the number of unresolved cells after logical deduction will be <= 40 (actually all 9 cells are unresolved because any cell could be 1 or 0 under logical deduction, e.g. row 0 has [1] which could be [1,0,0], [0,1,0], [0,0,1].
    # So logical deduction alone resolves nothing, but DFS should find a solution.
    rows = [[1], [1], [1]]
    cols = [[1], [1], [1]]
    result = solve_picross(3, 3, rows, cols)
    assert result["status"] == "solved"
    # Ensure the solution matches the clues
    sol = result["solution"]
    assert len(sol) == 3
    assert all(len(row) == 3 for row in sol)
    # Check rows match [1]
    for r in range(3):
        assert sum(sol[r]) == 1
    # Check cols match [1]
    for c in range(3):
        assert sum(sol[r][c] for r in range(3)) == 1
