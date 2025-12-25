import React, { useState } from 'react';
import LunarMap from '../components/LunarMap';
import SpectralChart from '../components/SpectralChart';

export default function Home() {
  const [abundance, setAbundance] = useState(null);

  const handleData = (data) => {
    setAbundance(data);
  };

  // Generate a mock spectrum from abundance (e.g., average over map)
  const spectrum = (() => {
    if (!abundance?.abundance) return null;
    const { Mg, Al, Si } = abundance.abundance;
    const avg = (arr) => arr.flat().reduce((a, b) => a + b, 0) / (arr.length * arr[0].length);
    const mgAvg = avg(Mg);
    const alAvg = avg(Al);
    const siAvg = avg(Si);
    const channels = 128;
    const mg = Array.from({ length: channels }, (_, i) => mgAvg * Math.exp(-((i - 30) ** 2) / (2 * 10 ** 2)));
    const al = Array.from({ length: channels }, (_, i) => alAvg * Math.exp(-((i - 60) ** 2) / (2 * 12 ** 2)));
    const si = Array.from({ length: channels }, (_, i) => siAvg * Math.exp(-((i - 90) ** 2) / (2 * 14 ** 2)));
    return { channels, Mg: mg, Al: al, Si: si };
  })();

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: 16 }}>
      <LunarMap onData={handleData} />
      {spectrum && <SpectralChart spectrum={spectrum} />}
    </div>
  );
}
