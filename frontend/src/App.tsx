import { useState, useEffect, useCallback } from 'react';
import './App.css';
import { Sidebar } from './components/Sidebar';
import { PicrossBoard } from './components/PicrossBoard';

function App() {
  const [width, setWidth] = useState<number>(5);
  const [height, setHeight] = useState<number>(5);
  const [rows, setRows] = useState<number[][]>([]);
  const [cols, setCols] = useState<number[][]>([]);
  const [grid, setGrid] = useState<number[][]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string>('');

  // Reinitialize board data if dimensions modify
  const initializeBoard = useCallback(() => {
    setRows(Array.from({ length: height }, () => [1]));
    setCols(Array.from({ length: width }, () => [1]));
    setGrid(Array.from({ length: height }, () => Array(width).fill(0)));
    setErrorMsg('');
  }, [width, height]);

  useEffect(() => {
    initializeBoard();
  }, [initializeBoard]);

  const handleReset = () => {
    initializeBoard();
  };

  const handleSolve = async () => {
    setIsLoading(true);
    setErrorMsg('');
    try {
      const response = await fetch('/api/solve', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ width, height, rows, cols }),
      });
      
      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.detail || 'Solver execution failed.');
      }

      const data = await response.json();
      if (data.status === 'solved') {
        setGrid(data.solution);
      } else {
        setErrorMsg(data.error || 'Puzzle is too complex or unsolvable.');
      }
    } catch (err: any) {
      setErrorMsg(err.message || 'Connecting to solver API failed.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="app-container">
      <Sidebar 
        width={width} 
        height={height} 
        setWidth={setWidth} 
        setHeight={setHeight} 
        onReset={handleReset} 
        onSolve={handleSolve}
        isLoading={isLoading}
      />
      <div className="main-content glass-card" style={{ display: 'flex', flexDirection: 'column', gap: '20px', overflowX: 'auto', maxWidth: 'calc(100vw - 400px)' }}>
        <h2>Interactive Board</h2>
        {errorMsg && <div style={{ color: 'var(--accent-neon)', fontWeight: 'bold' }}>Error: {errorMsg}</div>}
        <PicrossBoard 
          width={width}
          height={height}
          rows={rows}
          cols={cols}
          grid={grid}
          setRows={setRows}
          setCols={setCols}
          setGrid={setGrid}
        />
      </div>
    </div>
  );
}

export default App;
