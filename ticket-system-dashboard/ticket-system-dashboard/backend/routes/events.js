const express = require('express');
const router = express.Router();
const Event = require('../models/Event');

router.post('/', async (req, res) => {
  const { title, description } = req.body;
  const newEvent = new Event({ title, description });
  await newEvent.save();
  res.json({ success: true, event: newEvent });
});

router.get('/', async (req, res) => {
  const events = await Event.find().sort({ createdAt: -1 });
  res.json(events);
});

module.exports = router;
