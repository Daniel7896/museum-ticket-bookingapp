const express = require('express');
const session = require('express-session');
const cors = require('cors');
const bodyParser = require('body-parser');
const connectDB = require('./config/db');
const path = require('path');

const app = express();
connectDB();

app.use(cors());
app.use(bodyParser.json());
app.use(session({
  secret: 'dashboardSecret',
  resave: false,
  saveUninitialized: true
}));

// API routes
app.use('/api/auth', require('./routes/auth'));
app.use('/api/bookings', require('./routes/bookings'));
app.use('/api/events', require('./routes/events'));

// Serve frontend static files
app.use(express.static(path.join(__dirname, '../frontend')));

// Fallback route (e.g., for direct link access)
app.get('*', (req, res) => {
  res.sendFile(path.join(__dirname, '../frontend/login.html'));
});

const PORT = 5000;
app.listen(PORT, () => console.log(`Server running on port ${PORT}`));
