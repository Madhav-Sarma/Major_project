import React from 'react';
import Plot from 'react-plotly.js';

export default function SpectralChart({ spectrum }) {
  // Expect spectrum as { Mg: number[], Al: number[], Si: number[] } or counts per channel
  const channels = Array.from({ length: spectrum?.channels || 128 }, (_, i) => i);
  const mg = spectrum?.Mg || channels.map(() => 0);
  const al = spectrum?.Al || channels.map(() => 0);
  const si = spectrum?.Si || channels.map(() => 0);

  return (
    <Plot
      data={[
        { x: channels, y: mg, type: 'scatter', mode: 'lines', name: 'Mg' },
        { x: channels, y: al, type: 'scatter', mode: 'lines', name: 'Al' },
        { x: channels, y: si, type: 'scatter', mode: 'lines', name: 'Si' },
      ]}
      layout={{ title: 'XRF Spectral Peaks (Count vs Channel)', xaxis: { title: 'Channel' }, yaxis: { title: 'Counts' }, height: 300 }}
      style={{ width: '100%' }}
    />
  );
}
