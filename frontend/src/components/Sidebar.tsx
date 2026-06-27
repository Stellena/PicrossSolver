import React from 'react';

interface SidebarProps {
  width: number;
  height: number;
  setWidth: (w: number) => void;
  setHeight: (h: number) => void;
  onReset: () => void;
  onSolve: () => void;
  isLoading: boolean;
}

export const Sidebar: React.FC<SidebarProps> = ({
  width,
  height,
  setWidth,
  setHeight,
  onReset,
  onSolve,
  isLoading
}) => {
  return (
    <div className="sidebar glass-card">
      <h1>GemCross</h1>
      <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', lineHeight: '1.4' }}>
        Picross Image Scanner & Automated Solving Engine
      </p>
      
      <div style={{ display: 'flex', flexDirection: 'column', gap: '20px', marginTop: '20px' }}>
        <div>
          <div style={{ display: 'flex', justifyContent: 'between', alignItems: 'center', marginBottom: '8px' }}>
            <span style={{ fontWeight: 500 }}>Width:</span>
            <span style={{ marginLeft: 'auto', color: 'var(--accent-teal)', fontWeight: 'bold' }}>{width} px</span>
          </div>
          <input 
            type="range" 
            min="5" 
            max="20" 
            value={width} 
            onChange={(e) => setWidth(parseInt(e.target.value))}
            style={{ width: '100%' }}
          />
        </div>

        <div>
          <div style={{ display: 'flex', justifyContent: 'between', alignItems: 'center', marginBottom: '8px' }}>
            <span style={{ fontWeight: 500 }}>Height:</span>
            <span style={{ marginLeft: 'auto', color: 'var(--accent-teal)', fontWeight: 'bold' }}>{height} px</span>
          </div>
          <input 
            type="range" 
            min="5" 
            max="20" 
            value={height} 
            onChange={(e) => setHeight(parseInt(e.target.value))}
            style={{ width: '100%' }}
          />
        </div>
      </div>

      <div style={{ marginTop: 'auto', display: 'flex', flexDirection: 'column', gap: '12px' }}>
        <button className="btn" onClick={onSolve} disabled={isLoading}>
          {isLoading ? 'Solving...' : 'Solve Puzzle'}
        </button>
        <button className="btn btn-secondary" onClick={onReset}>
          Reset Board
        </button>
      </div>
    </div>
  );
};
