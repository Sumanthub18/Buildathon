const API_BASE = "http://localhost:5000/api";

async function checkHealth() {
  const badge = document.getElementById("api-status");
  try {
    const res = await fetch(`${API_BASE}/health`);
    if (res.ok) {
      badge.textContent = "API Connected";
    } else {
      badge.textContent = "API Unavailable";
    }
  } catch {
    badge.textContent = "API Offline";
  }
}

async function refreshLists() {
  try {
    const [donRes, reqRes, matRes] = await Promise.all([
      fetch(`${API_BASE}/donations`),
      fetch(`${API_BASE}/requests`),
      fetch(`${API_BASE}/matches`),
    ]);

    const { donations = [] } = await donRes.json();
    const { requests = [] } = await reqRes.json();
    const { matches = [] } = await matRes.json();

    document.getElementById("donations-list").innerHTML = donations
      .map(
        (d) =>
          `<li><strong>${d.food_name}</strong> (${d.remaining_quantity}/${d.quantity} ${d.unit}) — ${d.donor_name} [${d.status}]</li>`
      )
      .join("");

    document.getElementById("requests-list").innerHTML = requests
      .map(
        (r) =>
          `<li><strong>${r.recipient_name}</strong> needs ${r.remaining_needed}/${r.quantity} ${r.unit} [${r.status}]</li>`
      )
      .join("");

    document.getElementById("matches-list").innerHTML = matches
      .map(
        (m) =>
          `<li>${m.food_name}: ${m.allocated_quantity} ${m.unit} from <strong>${m.donor_name}</strong> → <strong>${m.recipient_name}</strong> (${m.status})</li>`
      )
      .join("");
  } catch (err) {
    console.error("Failed to load lists:", err);
  }
}

document.getElementById("donation-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(e.target).entries());
  await fetch(`${API_BASE}/donations`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  e.target.reset();
  await refreshLists();
});

document.getElementById("request-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(e.target).entries());
  await fetch(`${API_BASE}/requests`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  e.target.reset();
  await refreshLists();
});

document.getElementById("run-matching-btn").addEventListener("click", async () => {
  await fetch(`${API_BASE}/matches/run`, { method: "POST" });
  await refreshLists();
});

checkHealth();
refreshLists();
