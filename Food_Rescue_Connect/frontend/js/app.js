const API_BASE = "http://localhost:5000/api";
const TOKEN_KEY = "frc_access_token";

let currentUser = null;

function getToken() {
  return localStorage.getItem(TOKEN_KEY) || "";
}

function setToken(token) {
  if (token) {
    localStorage.setItem(TOKEN_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_KEY);
  }
}

function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function showAlert(message, variant = "success") {
  const box = document.getElementById("alert-box");
  box.className = `alert alert-${variant}`;
  box.textContent = message;
  box.classList.remove("d-none");
}

async function apiFetch(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  const token = getToken();
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }
  if (options.body && !headers["Content-Type"]) {
    headers["Content-Type"] = "application/json";
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
    credentials: "include",
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.error || `Request failed (${res.status})`);
  }
  return data;
}

async function checkHealth() {
  const badge = document.getElementById("api-status");
  const sbBadge = document.getElementById("supabase-status");
  try {
    const data = await apiFetch("/health");
    badge.textContent = "API Connected";
    badge.className = "badge text-bg-success";
    sbBadge.textContent = data.supabase_configured
      ? "Supabase: Configured"
      : "Supabase: Key Pending";
  } catch {
    badge.textContent = "API Offline";
    badge.className = "badge text-bg-danger";
    sbBadge.textContent = "Supabase: Unknown";
  }
}

function updateAuthUI() {
  const userBadge = document.getElementById("user-badge");
  const logoutBtn = document.getElementById("logout-btn");
  const sessionDetails = document.getElementById("session-details");

  if (currentUser) {
    userBadge.textContent = `${currentUser.full_name} (${currentUser.role})`;
    userBadge.classList.remove("d-none");
    logoutBtn.classList.remove("d-none");
    sessionDetails.textContent = `Signed in as ${currentUser.email} — role: ${currentUser.role}, status: ${currentUser.account_status}`;
    renderProfileFormForRole(currentUser.role);
  } else {
    userBadge.classList.add("d-none");
    logoutBtn.classList.add("d-none");
    sessionDetails.textContent = "Not signed in.";
    document.getElementById("profile-fields").innerHTML = "";
    document.getElementById("save-profile-btn").classList.add("d-none");
  }
}

function renderProfileFormForRole(role) {
  const container = document.getElementById("profile-fields");
  const saveBtn = document.getElementById("save-profile-btn");
  saveBtn.classList.remove("d-none");

  if (role === "donor") {
    container.innerHTML = `
      <input class="form-control" name="full_name" placeholder="Full Name" required />
      <input class="form-control" name="phone" placeholder="Phone Number" required />
      <input class="form-control" name="email" type="email" placeholder="Email" required />
      <input class="form-control" name="address" placeholder="Address" required />
      <input class="form-control" name="location" placeholder="Location / Neighborhood" required />
    `;
  } else if (role === "ngo") {
    container.innerHTML = `
      <input class="form-control" name="organization_name" placeholder="Organization Name" required />
      <input class="form-control" name="registration_number" placeholder="Registration Number" required />
      <input class="form-control" name="contact_person" placeholder="Contact Person" required />
      <input class="form-control" name="phone" placeholder="Phone Number" required />
      <input class="form-control" name="address" placeholder="Address" required />
      <input class="form-control" name="dietary_preferences" placeholder="Dietary Preferences" />
      <div class="d-flex gap-3 pt-1">
        <label class="form-check-label"><input class="form-check-input me-1" type="checkbox" name="cat" value="Vegetarian" checked />Vegetarian</label>
        <label class="form-check-label"><input class="form-check-input me-1" type="checkbox" name="cat" value="Non-Vegetarian" />Non-Vegetarian</label>
        <label class="form-check-label"><input class="form-check-input me-1" type="checkbox" name="cat" value="Vegan" checked />Vegan</label>
      </div>
    `;
  } else if (role === "volunteer") {
    container.innerHTML = `
      <input class="form-control" name="full_name" placeholder="Full Name" required />
      <input class="form-control" name="phone" placeholder="Phone Number" required />
      <input class="form-control" name="location" placeholder="Base Location" required />
      <div class="form-check">
        <input class="form-check-input" type="checkbox" name="is_available" id="vol-avail" checked />
        <label class="form-check-label" for="vol-avail">Available for pickups</label>
      </div>
    `;
  } else {
    container.innerHTML = `<p class="text-muted mb-0">Admin accounts use the Admin Console tab.</p>`;
    saveBtn.classList.add("d-none");
  }
}

async function restoreSession() {
  if (!getToken()) {
    updateAuthUI();
    return;
  }
  try {
    const data = await apiFetch("/auth/me");
    currentUser = data.user;
    updateAuthUI();
    await refreshNotifications();
  } catch {
    setToken("");
    currentUser = null;
    updateAuthUI();
  }
}

async function refreshLists() {
  try {
    const [{ donations = [] }, { requests = [] }, { matches = [] }] = await Promise.all([
      apiFetch("/donations"),
      apiFetch("/requests"),
      apiFetch("/matches"),
    ]);

    document.getElementById("donations-list").innerHTML = donations
      .map(
        (d) =>
          `<li class="list-group-item"><strong>${escapeHtml(d.food_name)}</strong> (${escapeHtml(d.remaining_quantity)}/${escapeHtml(d.quantity)} ${escapeHtml(d.unit)}) — ${escapeHtml(d.donor_name)} [${escapeHtml(d.status)}]</li>`
      )
      .join("");

    document.getElementById("requests-list").innerHTML = requests
      .map(
        (r) =>
          `<li class="list-group-item"><strong>${escapeHtml(r.recipient_name)}</strong> needs ${escapeHtml(r.remaining_needed)}/${escapeHtml(r.quantity)} ${escapeHtml(r.unit)} [${escapeHtml(r.status)}]</li>`
      )
      .join("");

    document.getElementById("matches-list").innerHTML = matches
      .map(
        (m) =>
          `<li class="list-group-item">${escapeHtml(m.food_name)}: ${escapeHtml(m.allocated_quantity)} ${escapeHtml(m.unit)} from <strong>${escapeHtml(m.donor_name)}</strong> &rarr; <strong>${escapeHtml(m.recipient_name)}</strong> (${escapeHtml(m.status)})</li>`
      )
      .join("");
  } catch (err) {
    console.error("Failed to load operational lists:", err);
  }
}

async function refreshNotifications() {
  if (!currentUser) return;
  try {
    const [listData, countData] = await Promise.all([
      apiFetch("/notifications"),
      apiFetch("/notifications/unread-count"),
    ]);
    document.getElementById("unread-badge").textContent = countData.unread_count ?? 0;
    const items = listData.notifications || [];
    document.getElementById("notifications-list").innerHTML = items.length
      ? items
          .map(
            (n) => `
        <li class="list-group-item d-flex justify-content-between align-items-start gap-2">
          <div>
            <div class="fw-semibold">${escapeHtml(n.title)} ${n.is_read ? "" : '<span class="badge text-bg-primary">New</span>'}</div>
            <div class="small text-muted">${escapeHtml(n.message)}</div>
          </div>
          <div class="btn-group btn-group-sm">
            ${n.is_read ? "" : `<button class="btn btn-outline-success" onclick="markNotificationRead(${Number(n.id)})">Read</button>`}
            <button class="btn btn-outline-danger" onclick="deleteNotification(${Number(n.id)})">Delete</button>
          </div>
        </li>`
          )
          .join("")
      : '<li class="list-group-item text-muted">No notifications yet.</li>';
  } catch (err) {
    showAlert(err.message, "danger");
  }
}

async function markNotificationRead(id) {
  try {
    await apiFetch(`/notifications/${id}/read`, { method: "PATCH" });
    await refreshNotifications();
  } catch (err) {
    showAlert(err.message, "danger");
  }
}

async function deleteNotification(id) {
  try {
    await apiFetch(`/notifications/${id}`, { method: "DELETE" });
    await refreshNotifications();
  } catch (err) {
    showAlert(err.message, "danger");
  }
}

async function loadAdminData() {
  try {
    const [usersData, pendingData, reportedData] = await Promise.all([
      apiFetch("/admin/users"),
      apiFetch("/admin/verifications/pending"),
      apiFetch("/admin/reported-listings"),
    ]);
    document.getElementById("admin-users-list").innerHTML = (usersData.users || [])
      .map(
        (u) => `
      <li class="list-group-item d-flex justify-content-between align-items-center">
        <span>${escapeHtml(u.full_name)} (${escapeHtml(u.role)}) — <strong>${escapeHtml(u.account_status)}</strong></span>
        <div class="btn-group btn-group-sm">
          <button class="btn btn-outline-success" onclick="adminModeration('${escapeHtml(u.id)}','approve')">Approve</button>
          <button class="btn btn-outline-warning" onclick="adminModeration('${escapeHtml(u.id)}','suspend')">Suspend</button>
        </div>
      </li>`
      )
      .join("");

    document.getElementById("admin-pending-list").innerHTML = (pendingData.pending_verifications || [])
      .map(
        (v) => `<li class="list-group-item">Pending ${escapeHtml(v.entity_type)} for user ${escapeHtml(v.user_id)}</li>`
      )
      .join("");

    document.getElementById("admin-reported-list").innerHTML = (reportedData.reported_listings || [])
      .map(
        (d) => `<li class="list-group-item text-danger">Reported: ${escapeHtml(d.food_name)} — ${escapeHtml(d.report_reason)}</li>`
      )
      .join("");
  } catch (err) {
    showAlert(err.message, "danger");
  }
}

async function adminModeration(userId, action) {
  try {
    const body = action === "suspend" ? { reason: "Suspended via Admin Console" } : {};
    await apiFetch(`/admin/accounts/${userId}/${action}`, {
      method: "POST",
      body: JSON.stringify(body),
    });
    showAlert(`Account ${action} action completed.`);
    await loadAdminData();
  } catch (err) {
    showAlert(err.message, "danger");
  }
}

window.markNotificationRead = markNotificationRead;
window.deleteNotification = deleteNotification;
window.adminModeration = adminModeration;

document.getElementById("donation-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const data = Object.fromEntries(new FormData(e.target).entries());
    await apiFetch("/donations", { method: "POST", body: JSON.stringify(data) });
    e.target.reset();
    showAlert("Donation submitted.");
    await refreshLists();
  } catch (err) {
    showAlert(err.message, "danger");
  }
});

document.getElementById("request-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const data = Object.fromEntries(new FormData(e.target).entries());
    await apiFetch("/requests", { method: "POST", body: JSON.stringify(data) });
    e.target.reset();
    showAlert("Food request submitted.");
    await refreshLists();
  } catch (err) {
    showAlert(err.message, "danger");
  }
});

document.getElementById("run-matching-btn").addEventListener("click", async () => {
  try {
    const res = await apiFetch("/matches/run", { method: "POST" });
    showAlert(`Matching complete (${res.count || 0} matches created).`);
    await refreshLists();
  } catch (err) {
    showAlert(err.message, "danger");
  }
});

document.getElementById("register-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const data = Object.fromEntries(new FormData(e.target).entries());
    const res = await apiFetch("/auth/register", { method: "POST", body: JSON.stringify(data) });
    if (res.session && res.session.access_token) {
      setToken(res.session.access_token);
      currentUser = res.user;
      updateAuthUI();
    }
    e.target.reset();
    showAlert("Registration successful.");
  } catch (err) {
    showAlert(err.message, "danger");
  }
});

document.getElementById("login-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const data = Object.fromEntries(new FormData(e.target).entries());
    const res = await apiFetch("/auth/login", { method: "POST", body: JSON.stringify(data) });
    setToken(res.session.access_token);
    currentUser = res.user;
    updateAuthUI();
    await refreshNotifications();
    showAlert(`Welcome back, ${res.user.full_name}!`);
  } catch (err) {
    showAlert(err.message, "danger");
  }
});

document.getElementById("logout-btn").addEventListener("click", async () => {
  try {
    await apiFetch("/auth/logout", { method: "POST" });
  } catch {
    // Clear client state regardless of server token expiry
  }
  setToken("");
  currentUser = null;
  updateAuthUI();
  showAlert("Signed out.", "info");
});

document.getElementById("load-profile-btn").addEventListener("click", async () => {
  try {
    const data = await apiFetch("/profiles/me");
    const out = document.getElementById("profile-output");
    out.textContent = JSON.stringify(data, null, 2);
    out.classList.remove("d-none");
  } catch (err) {
    showAlert(err.message, "danger");
  }
});

document.getElementById("profile-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const formData = new FormData(e.target);
    const payload = Object.fromEntries(formData.entries());
    if (currentUser && currentUser.role === "ngo") {
      payload.accepted_food_categories = formData.getAll("cat");
      delete payload.cat;
    }
    if (currentUser && currentUser.role === "volunteer") {
      payload.is_available = document.getElementById("vol-avail").checked;
    }
    const res = await apiFetch("/profiles/me", { method: "PUT", body: JSON.stringify(payload) });
    const out = document.getElementById("profile-output");
    out.textContent = JSON.stringify(res, null, 2);
    out.classList.remove("d-none");
    showAlert("Profile saved.");
  } catch (err) {
    showAlert(err.message, "danger");
  }
});

document.getElementById("refresh-notifs-btn").addEventListener("click", refreshNotifications);
document.getElementById("mark-all-read-btn").addEventListener("click", async () => {
  try {
    await apiFetch("/notifications/read-all", { method: "PATCH" });
    await refreshNotifications();
  } catch (err) {
    showAlert(err.message, "danger");
  }
});

document.getElementById("admin-alert-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const data = Object.fromEntries(new FormData(e.target).entries());
    await apiFetch("/notifications/events/admin-alert", {
      method: "POST",
      body: JSON.stringify(data),
    });
    e.target.reset();
    showAlert("Alert dispatched to administrators.");
  } catch (err) {
    showAlert(err.message, "danger");
  }
});

document.getElementById("load-admin-btn").addEventListener("click", loadAdminData);

checkHealth();
restoreSession();
refreshLists();
