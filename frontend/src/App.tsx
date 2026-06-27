import { useState, useEffect, useCallback } from 'react';
import './App.css';
import { Sidebar } from './components/Sidebar';
import { PicrossBoard } from './components/PicrossBoard';
import { FileUpload } from './components/FileUpload';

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

  const resizeBoard = useCallback(() => {
    setRows((prev) => Array.from({ length: height }, (_, i) => prev[i] || [1]));
    setCols((prev) => Array.from({ length: width }, (_, i) => prev[i] || [1]));
    setGrid((prev) =>
      Array.from({ length: height }, (_, r) =>
        Array.from({ length: width }, (_, c) => prev[r]?.[c] ?? 0)
      )
    );
    setErrorMsg('');
  }, [width, height]);

  useEffect(() => {
    // Only resize if dimensions do not match the state lengths.
    // This prevents overwriting rows/cols during recognition complete.
    if (rows.length !== height || cols.length !== width) {
      resizeBoard();
    }
  }, [width, height, rows.length, cols.length, resizeBoard]);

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

  const handleRecognitionComplete = (data: {
    width: number;
    height: number;
    rows: number[][];
    cols: number[][];
    error?: string;
  }) => {
    if (data.error) {
      setErrorMsg(data.error);
      return;
    }

    if (data.width < 5 || data.width > 20 || data.height < 5 || data.height > 20) {
      setErrorMsg(`Grid dimensions of ${data.width}x${data.height} are invalid. Grid width and height must be between 5 and 20.`);
      return;
    }

    setErrorMsg('');
    setWidth(data.width);
    setHeight(data.height);
    setRows(data.rows);
    setCols(data.cols);
    setGrid(Array.from({ length: data.height }, () => Array(data.width).fill(0)));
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
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', width: '100%', gap: '20px' }}>
          <h2>Interactive Board</h2>
          <div style={{ width: '300px' }}>
            <FileUpload onRecognitionComplete={handleRecognitionComplete} />
          </div>
        </div>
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
