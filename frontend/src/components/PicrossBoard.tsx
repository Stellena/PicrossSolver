import React from 'react';

interface PicrossBoardProps {
  width: number;
  height: number;
  rows: number[][];
  cols: number[][];
  grid: number[][];
  setRows: (rows: number[][]) => void;
  setCols: (cols: number[][]) => void;
  setGrid: (grid: number[][]) => void;
}

export const PicrossBoard: React.FC<PicrossBoardProps> = ({
  width,
  height,
  rows,
  cols,
  grid,
  setRows,
  setCols,
  setGrid
}) => {
  // Updates specific row hint index val
  const handleRowHintChange = (rowIndex: number, valIndex: number, value: string) => {
    const parsed = value === "" ? 0 : (parseInt(value) || 0);
    const nextRows = rows.map((r, i) => 
      i === rowIndex ? r.map((val, vi) => vi === valIndex ? parsed : val) : r
    );
    setRows(nextRows);
  };

  const handleAddRowHint = (rowIndex: number) => {
    const nextRows = rows.map((r, i) => 
      i === rowIndex ? [...r, 1] : r
    );
    setRows(nextRows);
  };

  const handleRemoveRowHint = (rowIndex: number) => {
    const nextRows = rows.map((r, i) => 
      i === rowIndex ? r.slice(0, -1) : r
    );
    setRows(nextRows);
  };

  // Updates specific column hint index val
  const handleColHintChange = (colIndex: number, valIndex: number, value: string) => {
    const parsed = value === "" ? 0 : (parseInt(value) || 0);
    const nextCols = cols.map((c, i) => 
      i === colIndex ? c.map((val, vi) => vi === valIndex ? parsed : val) : c
    );
    setCols(nextCols);
  };

  const handleAddColHint = (colIndex: number) => {
    const nextCols = cols.map((c, i) => 
      i === colIndex ? [...c, 1] : c
    );
    setCols(nextCols);
  };

  const handleRemoveColHint = (colIndex: number) => {
    const nextCols = cols.map((c, i) => 
      i === colIndex ? c.slice(0, -1) : c
    );
    setCols(nextCols);
  };

  return (
    <div className="picross-table-wrapper" style={{ display: 'grid', gridTemplateColumns: `120px repeat(${width}, 40px)`, gap: '4px' }}>
      {/* Top-Left Empty Junction cell */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <span style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>Row \ Col</span>
      </div>

      {/* Column Hints Header */}
      {cols.map((colHints, c) => (
        <div key={`col-hint-${c}`} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', background: 'rgba(0, 242, 254, 0.05)', borderRadius: '4px', padding: '4px 0' }}>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '2px', flexGrow: 1, justifyContent: 'flex-end' }}>
            {colHints.map((hint, hi) => (
              <input
                key={`col-hint-${c}-${hi}`}
                type="number"
                min="1"
                value={hint === 0 ? "" : hint}
                onChange={(e) => handleColHintChange(c, hi, e.target.value)}
                style={{ width: '32px', textAlign: 'center', background: 'transparent', border: 'none', borderBottom: '1px solid var(--accent-teal)', color: '#fff', outline: 'none' }}
              />
            ))}
          </div>
          <div style={{ display: 'flex', gap: '2px', marginTop: '4px' }}>
            <button onClick={() => handleAddColHint(c)} style={{ border: 'none', background: 'rgba(255,255,255,0.1)', color: '#fff', cursor: 'pointer', fontSize: '0.7rem', padding: '0 4px' }}>+</button>
            <button onClick={() => handleRemoveColHint(c)} style={{ border: 'none', background: 'rgba(255,255,255,0.1)', color: '#fff', cursor: 'pointer', fontSize: '0.7rem', padding: '0 4px' }}>-</button>
          </div>
        </div>
      ))}

      {/* Rows with Row Hint + cells */}
      {Array.from({ length: height }).map((_, r) => (
        <React.Fragment key={`row-frag-${r}`}>
          {/* Row Hints Cell */}
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'flex-end', background: 'rgba(79, 172, 254, 0.05)', borderRadius: '4px', padding: '0 6px', gap: '2px' }}>
            <div style={{ display: 'flex', gap: '2px', marginRight: 'auto' }}>
              <button onClick={() => handleAddRowHint(r)} style={{ border: 'none', background: 'rgba(255,255,255,0.1)', color: '#fff', cursor: 'pointer', fontSize: '0.7rem', padding: '0 4px' }}>+</button>
              <button onClick={() => handleRemoveRowHint(r)} style={{ border: 'none', background: 'rgba(255,255,255,0.1)', color: '#fff', cursor: 'pointer', fontSize: '0.7rem', padding: '0 4px' }}>-</button>
            </div>
            {rows[r]?.map((hint, hi) => (
              <input
                key={`row-hint-${r}-${hi}`}
                type="number"
                min="1"
                value={hint === 0 ? "" : hint}
                onChange={(e) => handleRowHintChange(r, hi, e.target.value)}
                style={{ width: '32px', textAlign: 'center', background: 'transparent', border: 'none', borderBottom: '1px solid var(--accent-blue)', color: '#fff', outline: 'none' }}
              />
            ))}
          </div>

          {/* Matrix Columns */}
          {Array.from({ length: width }).map((_, c) => {
            const cellVal = grid[r]?.[c] ?? 0;
            return (
              <div
                key={`cell-${r}-${c}`}
                style={{
                  width: '40px',
                  height: '40px',
                  border: '1px solid rgba(255,255,255,0.1)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  cursor: 'pointer',
                  borderRadius: '4px',
                  background: cellVal === 1 
                    ? 'linear-gradient(135deg, var(--accent-blue), var(--accent-teal))' 
                    : 'rgba(255,255,255,0.02)',
                  transition: 'background 0.3s'
                }}
                onClick={() => {
                  const nextGrid = grid.map(row => [...row]);
                  nextGrid[r][c] = cellVal === 1 ? 0 : 1;
                  setGrid(nextGrid);
                }}
              >
                {cellVal === 0 && <span style={{ color: 'rgba(255,255,255,0.1)', fontSize: '0.8rem' }}>•</span>}
                {cellVal === 1 && <div style={{ width: '100%', height: '100%', borderRadius: '4px' }}></div>}
              </div>
            );
          })}
        </React.Fragment>
      ))}
    </div>
  );
};
