const mongoose = require('mongoose');

const AbundanceCacheSchema = new mongoose.Schema({
  lat: { type: Number, required: true },
  lon: { type: Number, required: true },
  data: { type: mongoose.Schema.Types.Mixed, required: true },
  createdAt: { type: Date, default: Date.now, expires: '7d' }, // auto-expire after 7 days
});

AbundanceCacheSchema.index({ lat: 1, lon: 1 }, { unique: true });

module.exports = mongoose.model('AbundanceCache', AbundanceCacheSchema);
