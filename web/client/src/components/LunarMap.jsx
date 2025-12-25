import React, { useState, useCallback } from 'react';
import { MapContainer, TileLayer, Marker, useMapEvents } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';

function ClickHandler({ onClick }) {
  useMapEvents({
    click(e) {
      const { lat, lng } = e.latlng;
      onClick({ lat, lon: lng });
    },
  });
  return null;
}

export default function LunarMap({ onData }) {
  const [position, setPosition] = useState([0, 0]);
  const [layer, setLayer] = useState('dl'); // 'raw' or 'dl'

  const handleClick = useCallback(async ({ lat, lon }) => {
    setPosition([lat, lon]);
    try {
      const nodeUrl = process.env.REACT_APP_NODE_URL || 'http://localhost:3001';
      const res = await fetch(`${nodeUrl}/api/abundance?lat=${lat}&lon=${lon}`);
      const data = await res.json();
      onData?.(data);
    } catch (err) {
      console.error('Fetch abundance error:', err);
    }
  }, [onData]);

  return (
    <div style={{ width: '100%', height: '500px' }}>
      <div style={{ marginBottom: 8 }}>
        <label style={{ marginRight: 8 }}>Layer:</label>
        <select value={layer} onChange={(e) => setLayer(e.target.value)}>
          <option value="raw">Raw CLASS Data</option>
          <option value="dl">DL-Enhanced Data</option>
        </select>
      </div>
      <MapContainer center={[0, 0]} zoom={2} style={{ height: '100%', width: '100%' }}>
        {/* Placeholder tiles; replace with lunar tiles or custom imagery */}
        {layer === 'raw' ? (
          <TileLayer
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            attribution="&copy; OpenStreetMap contributors"
          />
        ) : (
          <TileLayer
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            attribution="DL-Enhanced (placeholder over OSM)"
          />
        )}
        <ClickHandler onClick={handleClick} />
        <Marker position={position} />
      </MapContainer>
    </div>
  );
}
