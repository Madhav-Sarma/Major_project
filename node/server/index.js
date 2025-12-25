const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');
const dotenv = require('dotenv');

dotenv.config();

const app = express();
app.use(cors());
app.use(express.json());

// Routes
const abundanceRoute = require('./routes/abundance');
app.use('/api', abundanceRoute);

app.get('/health', (req, res) => {
  res.json({ status: 'ok' });
});

const PORT = process.env.PORT || 3001;
const MONGO_URI = process.env.MONGO_URI || 'mongodb://localhost:27017/lunar_mapping';

mongoose.connect(MONGO_URI, { dbName: 'lunar_mapping' })
  .then(() => {
    console.log('MongoDB connected');
    app.listen(PORT, () => console.log(`Node server listening on port ${PORT}`));
  })
  .catch((err) => {
    console.error('MongoDB connection error:', err);
    process.exit(1);
  });
