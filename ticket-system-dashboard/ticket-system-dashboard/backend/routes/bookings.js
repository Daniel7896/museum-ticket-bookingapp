const express = require('express');
const router = express.Router();
const Booking = require('../models/Booking');

router.get('/count', async (req, res) => {
  const count = await Booking.countDocuments();
  res.json({ count });
});

router.get('/daily', async (req, res) => {
  const dailyBookings = await Booking.aggregate([
    {
      $group: {
        _id: { $dateToString: { format: "%Y-%m-%d", date: "$date" } },
        count: { $sum: 1 },
      },
    },
    { $sort: { _id: 1 } },
  ]);
  res.json(dailyBookings);
});

router.get('/revenue', async (req, res) => {
  const monthlyRevenue = await Booking.aggregate([
    {
      $group: {
        _id: { month: { $month: "$date" }, year: { $year: "$date" } },
        total: { $sum: "$amount" },
      },
    },
    { $sort: { "_id.year": 1, "_id.month": 1 } },
  ]);
  res.json(monthlyRevenue);
});

router.get('/demographics', async (req, res) => {
  const demographics = await Booking.aggregate([
    {
      $group: {
        _id: "$type",
        count: { $sum: 1 },
      },
    },
  ]);
  res.json(demographics);
});

module.exports = router;
