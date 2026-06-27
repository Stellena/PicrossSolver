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
    # Contradictory clues on a valid 5x5 board (same sums, but logical contradiction)
    rows = [[5], [0], [0], [0], [0]]
    cols = [[0], [0], [0], [0], [5]]
    result = solve_picross(5, 5, rows, cols)
    assert result["status"] == "unsolved"
    assert "contradiction" in result["error"].lower() or "no valid solutions" in result["error"].lower()

def test_solve_needs_dfs():
    # A simple 5x5 puzzle with multiple possibilities where logical deduction alone might not resolve all cells,
    # but DFS should resolve it.
    rows = [[1], [1], [1], [1], [1]]
    cols = [[1], [1], [1], [1], [1]]
    result = solve_picross(5, 5, rows, cols)
    assert result["status"] == "solved"
    sol = result["solution"]
    assert len(sol) == 5
    assert all(len(row) == 5 for row in sol)
    # Check rows match [1]
    for r in range(5):
        assert sum(sol[r]) == 1
    # Check cols match [1]
    for c in range(5):
        assert sum(sol[r][c] for r in range(5)) == 1

def test_grid_size_validation():
    # Too small width
    result = solve_picross(4, 5, [[1]] * 5, [[1]] * 4)
    assert result["status"] == "unsolved"
    assert "grid width and height must be between 5 and 20" in result["error"].lower()

    # Too small height
    result = solve_picross(5, 4, [[1]] * 4, [[1]] * 5)
    assert result["status"] == "unsolved"
    assert "grid width and height must be between 5 and 20" in result["error"].lower()

    # Too large width
    result = solve_picross(21, 5, [[1]] * 5, [[1]] * 21)
    assert result["status"] == "unsolved"
    assert "grid width and height must be between 5 and 20" in result["error"].lower()

    # Too large height
    result = solve_picross(5, 21, [[1]] * 21, [[1]] * 5)
    assert result["status"] == "unsolved"
    assert "grid width and height must be between 5 and 20" in result["error"].lower()

def test_clue_sum_mismatch():
    # Sum of rows is 5, sum of cols is 4
    rows = [[1], [1], [1], [1], [1]] # sum = 5
    cols = [[1], [1], [1], [1], [0]] # sum = 4
    result = solve_picross(5, 5, rows, cols)
    assert result["status"] == "unsolved"
    assert "do not match" in result["error"].lower()

def test_solve_timeout(monkeypatch):
    import time
    # Mock time.time to simulate a timeout immediately
    calls = [0.0]
    def mock_time():
        calls[0] += 2.0
        return calls[0]
    monkeypatch.setattr(time, "time", mock_time)
    
    rows = [[1], [1], [1], [1], [1]]
    cols = [[1], [1], [1], [1], [1]]
    result = solve_picross(5, 5, rows, cols)
    assert result["status"] == "unsolved"
    assert "timed out" in result["error"].lower() or "limit exceeded" in result["error"].lower()
