async function checkStatus() {
  const pill = document.getElementById("api-pill");
  const status = document.getElementById("api-status");
  const message = document.getElementById("api-message");
  pill.textContent = "Memeriksa";
  pill.className = "pill neutral";
  try {
    const r = await fetch("/api/status");
    const d = await r.json();
    status.textContent = d.connected ? "Merespons" : "Belum terhubung";
    message.textContent = d.message || "";
    pill.textContent = d.connected ? "ONLINE" : "PERIKSA";
    pill.className = "pill " + (d.connected ? "green" : "amber");
  } catch (e) {
    status.textContent = "Tidak tersedia";
    message.textContent = "Tidak dapat menghubungi server dashboard.";
    pill.textContent = "OFFLINE";
    pill.className = "pill amber";
  }
}

async function loadServices() {
  const summary = document.getElementById("service-summary");
  const list = document.getElementById("services-list");
  summary.textContent = "Memuat layanan…";
  list.innerHTML = "";
  try {
    const r = await fetch("/api/services");
    const d = await r.json();
    if (!d.ok) {
      summary.textContent = d.error || "Data layanan belum tersedia.";
      return;
    }
    summary.textContent = `${d.count} layanan diterima dari API.`;
    if (!d.services.length) {
      list.innerHTML = '<div class="empty-state">Belum ada layanan pada respons API.</div>';
      return;
    }
    for (const s of d.services) {
      const card = document.createElement("div");
      card.className = "service-item";
      const name = document.createElement("b");
      name.textContent = s.name;
      const meta = document.createElement("span");
      meta.textContent = [s.platform, s.action, s.service_id ? "ID " + s.service_id : ""].filter(Boolean).join(" · ");
      card.append(name, meta);
      list.appendChild(card);
    }
  } catch (e) {
    summary.textContent = "Gagal membaca data layanan.";
  }
}

checkStatus();
