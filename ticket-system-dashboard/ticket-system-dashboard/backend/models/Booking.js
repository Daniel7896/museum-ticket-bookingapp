const mongoose = require('mongoose');

const bookingSchema = new mongoose.Schema({
  date: { type: Date, required: true },
  type: { type: String, enum: ['adult', 'kid'], required: true },
  amount: { type: Number, required: true },
});

module.exports = mongoose.model('Booking', bookingSchema);
