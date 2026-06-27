import { useState } from 'react';
import './App.css';
import { Sidebar } from './components/Sidebar';

function App() {
  const [width, setWidth] = useState<number>(10);
  const [height, setHeight] = useState<number>(10);
  const [isLoading, setIsLoading] = useState<boolean>(false);

  const handleReset = () => {
    console.log('Resetting board');
  };

  const handleSolve = () => {
    setIsLoading(true);
    console.log('Solving picross');
    // Simulate loading for verification
    setTimeout(() => {
      setIsLoading(false);
    }, 1000);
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
      <div className="main-content glass-card">
        <h2>Interactive Board Editor</h2>
        <p style={{ color: 'var(--text-muted)' }}>Scaffolding setup completed.</p>
      </div>
    </div>
  );
}

export default App;
