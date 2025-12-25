const express = require('express');
const axios = require('axios');
const AbundanceCache = require('../models/AbundanceCache');

const router = express.Router();

router.get('/abundance', async (req, res) => {
  try {
    const lat = parseFloat(req.query.lat);
    const lon = parseFloat(req.query.lon);
    const patchSizePx = parseInt(req.query.patch_size_px || '128', 10);

    if (Number.isNaN(lat) || Number.isNaN(lon)) {
      return res.status(400).json({ error: 'lat and lon are required numeric query params' });
    }

    const existing = await AbundanceCache.findOne({ lat, lon }).lean();
    if (existing) {
      return res.json({ source: 'cache', ...existing.data });
    }

    const fastapiUrl = process.env.FASTAPI_URL || 'http://localhost:8000';
    const response = await axios.post(`${fastapiUrl}/predict`, {
      lat,
      lon,
      patch_size_px: patchSizePx,
    }, { timeout: 20000 });

    const data = response.data;

    await AbundanceCache.findOneAndUpdate(
      { lat, lon },
      { data, createdAt: new Date() },
      { upsert: true, new: true, setDefaultsOnInsert: true }
    );

    return res.json({ source: 'fastapi', ...data });
  } catch (err) {
    console.error(err);
    return res.status(500).json({ error: 'Internal server error', details: err.message });
  }
});

module.exports = router;
