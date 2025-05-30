document.addEventListener('DOMContentLoaded', () => {
  fetch('/api/bookings/count')
    .then(res => res.json())
    .then(data => {
      document.getElementById('ticketCount').textContent = data.count;
    });

  fetch('/api/bookings/revenue')
    .then(res => res.json())
    .then(data => {
      const totalRevenue = data.reduce((sum, item) => sum + item.total, 0);
      document.getElementById('revenue').textContent = `$${totalRevenue.toFixed(2)}`;
    });

  fetch('/api/bookings/demographics')
    .then(res => res.json())
    .then(data => {
      const demoText = data.map(d => `${d._id}: ${d.count}`).join(', ');
      document.getElementById('demographics').textContent = demoText;
    });

  fetch('/api/bookings/daily')
    .then(res => res.json())
    .then(data => {
      const dailyList = document.getElementById('dailyList');
      data.forEach(item => {
        const li = document.createElement('li');
        li.textContent = `${item._id}: ${item.count} bookings`;
        dailyList.appendChild(li);
      });
    });

  fetch('/api/events')
    .then(res => res.json())
    .then(events => {
      const eventList = document.getElementById('eventList');
      events.forEach(event => {
        const li = document.createElement('li');
        li.textContent = `${event.title}: ${event.description}`;
        eventList.appendChild(li);
      });
    });

  document.getElementById('eventForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const title = document.getElementById('eventTitle').value;
    const description = document.getElementById('eventDescription').value;

    const response = await fetch('/api/events', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title, description }),
    });

    const result = await response.json();
    if (result.success) {
      const eventList = document.getElementById('eventList');
      const li = document.createElement('li');
      li.textContent = `${result.event.title}: ${result.event.description}`;
      eventList.prepend(li);
      document.getElementById('eventForm').reset();
    } else {
      alert('Failed to add event.');
    }
  });
});

document.addEventListener("DOMContentLoaded", () => {
  // Fake Data
  const ticketCount = 1240;
  const revenue = "$18,560";
  const demographics = "Adults: 820, Kids: 420";
  const dailyBookings = [12, 19, 3, 5, 2, 3, 20]; // bookings for a week

  // Inject stats
  document.getElementById("ticketCount").innerText = ticketCount;
  document.getElementById("revenue").innerText = revenue;
  document.getElementById("demographics").innerText = demographics;

  // Chart.js Bar Chart
  const ctx = document.getElementById("dailyChart").getContext("2d");
  new Chart(ctx, {
    type: "bar",
    data: {
      labels: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
      datasets: [{
        label: "Tickets Booked",
        data: dailyBookings,
        backgroundColor: "rgba(52, 152, 219, 0.7)",
        borderColor: "rgba(41, 128, 185, 1)",
        borderWidth: 1
      }]
    },
    options: {
      responsive: true,
      scales: {
        y: {
          beginAtZero: true
        }
      }
    }
  });

  // Event Form Handler
  document.getElementById("eventForm").addEventListener("submit", function (e) {
    e.preventDefault();
    const title = document.getElementById("eventTitle").value;
    const description = document.getElementById("eventDescription").value;
    const listItem = document.createElement("li");
    listItem.innerHTML = `<strong>${title}:</strong> ${description}`;
    document.getElementById("eventList").appendChild(listItem);
    this.reset();
  });
});

  // Monthly Revenue Line Chart
  const revenueCtx = document.getElementById("revenueChart").getContext("2d");
  new Chart(revenueCtx, {
    type: "line",
    data: {
      labels: ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
      datasets: [{
        label: "Monthly Revenue ($)",
        data: [2500, 3100, 2800, 3500, 4000, 4660],
        fill: false,
        borderColor: "rgba(46, 204, 113, 1)",
        tension: 0.3
      }]
    },
    options: {
      responsive: true,
      scales: {
        y: {
          beginAtZero: true
        }
      }
    }
  });

  // Demographics Pie Chart
  const demoCtx = document.getElementById("demographicsChart").getContext("2d");
  new Chart(demoCtx, {
    type: "pie",
    data: {
      labels: ["Adults", "Kids"],
      datasets: [{
        data: [820, 420],
        backgroundColor: [
          "rgba(52, 152, 219, 0.7)",
          "rgba(241, 196, 15, 0.7)"
        ],
        borderColor: [
          "rgba(41, 128, 185, 1)",
          "rgba(243, 156, 18, 1)"
        ],
        borderWidth: 1
      }]
    },
    options: {
      responsive: true
    }
  });
