# Lunar Elemental Mapping System (MERN + PyTorch)

This project scaffolds a multi-modal deep learning pipeline and web stack for mapping lunar elemental abundances using Chandrayaan-2 CLASS XRF and LRO optical data.

## Folder Structure

- python/
  - models/
    - multimodal_unet.py
  - server/
    - main.py
    - utils/
      - data_io.py
      - weights.py
- node/
  - server/
    - index.js
    - routes/
      - abundance.js
    - models/
      - AbundanceCache.js
    - package.json
    - .env.example
- web/
  - client/
    - public/
      - index.html
    - src/
      - index.jsx
      - pages/
        - Home.jsx
      - components/
        - LunarMap.jsx
        - SpectralChart.jsx

## Python: Model + API

Install dependencies and run FastAPI:

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r python/requirements.txt
uvicorn python.server.main:app --reload --host 0.0.0.0 --port 8000
```

## Node: Caching Proxy

Set up the Node server to fetch from FastAPI and cache results in MongoDB:

```bash
cd node/server
copy .env.example .env
# edit .env for MONGO_URI and FASTAPI_URL
npm install
npm run start
```

The route `GET /api/abundance?lat=..&lon=..` will proxy to the FastAPI `/predict` and cache the response.

## React: Map + Chart Components

These are boilerplate components you can integrate into your React app:
- `LunarMap.jsx`: Displays a map (using react-leaflet) with a toggle between "Raw CLASS Data" and "DL-Enhanced Data" layers and sends clicks to the Node route.
- `SpectralChart.jsx`: Renders XRF spectra using react-plotly.js.
- `Home.jsx`: Example page composing the map and chart.

## Processing CLASS Level-1 ZIPs

Convert downloaded PRADAN bundles (e.g., `class_2025Dec20T081225391.zip`) into per-spectrum `.npz` files that include lat/lon, exposure, confidence weight, and Mg/Al/Si integrals:

```bash
# Activate your virtualenv first
python python/scripts/process_class_zip.py \
  --zip-path class_2025Dec20T081225391.zip \
  --output-dir data/class/l1_processed
```

Outputs:
- `data/class/l1_processed/<file>.npz` containing `energy`, `counts`, `lat`, `lon`, `weight`, and Mg/Al/Si integrals.
- `data/class/l1_processed/<zip>_manifest.json` summarizing all spectra.

You can feed these `.npz` files directly into the multi-modal pipeline by converting Mg/Al/Si integrals into sparse grids and using `weight` as the solar-flare-aware confidence map.

## Notes
- The data I/O utilities are stubs. Replace them with real loaders for LRO optical mosaic and CLASS XRF.
- The weighted loss (`weights.py`) is provided for training, not used in the prediction endpoint.
- The FastAPI `/predict` returns a 2D abundance map per element (Mg, Al, Si).
