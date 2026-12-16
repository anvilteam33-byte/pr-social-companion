async function checkStatus() {
  const pill = document.getElementById("api-pill");
  const status = document.getElementById("api-status");
  const message = document.getElementById("api-message");

  pill.textContent = "Memeriksa";
  pill.className = "pill neutral";

  try {
    const r = await fetch("/api/status");
    if (!r.ok) throw new Error("HTTP " + r.status);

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
    if (!r.ok) throw new Error("HTTP " + r.status);

    const d = await r.json();

    if (!d.ok) {
      summary.textContent = d.error || "Data layanan belum tersedia.";
      return;
    }

    summary.textContent = `${d.count} layanan diterima dari API.`;

    if (!d.services || !d.services.length) {
      list.textContent = "Belum ada layanan.";
      return;
    }

    for (const s of d.services) {
      const card = document.createElement("div");
      card.className = "service-item";

      const name = document.createElement("b");
      name.textContent = s.name || "Layanan";

      const meta = document.createElement("span");
      meta.textContent = [
        s.platform,
        s.action,
        s.service_id ? "ID " + s.service_id : ""
      ].filter(Boolean).join(" · ");

      const price = document.createElement("span");
      price.textContent = "Harga: " +
        (s.price ?? "Belum tersedia");

      card.append(name, meta, price);
      list.appendChild(card);
    }

  } catch (e) {
    summary.textContent = "Gagal membaca data layanan.";
  }
}


// ACCOUNT MONITORING
async function loadAccounts() {
  const summary = document.getElementById("account-summary");

  summary.textContent = "Mengambil data akun…";

  try {
    const r = await fetch("/api/accounts");
    if (!r.ok) throw new Error("HTTP " + r.status);

    const d = await r.json();

    if (!d.ok || !d.counts) {
      throw new Error("Format data akun tidak sesuai.");
    }

    const counts = d.counts;

    document.getElementById("account-active").textContent =
      counts.active ?? 0;

    document.getElementById("account-pending").textContent =
      counts.pending ?? 0;

    document.getElementById("account-failed").textContent =
      counts.failed ?? 0;

    summary.textContent =
      `${d.total ?? 0} akun terdaftar · ` +
      `${counts.unlinked ?? 0} belum terhubung · ` +
      `${counts.skipped ?? 0} dilewati`;

  } catch (e) {
    summary.textContent = "Gagal mengambil data akun: " + e.message;

    document.getElementById("account-active").textContent = "—";
    document.getElementById("account-pending").textContent = "—";
    document.getElementById("account-failed").textContent = "—";
  }
}


// Jalankan saat dashboard dibuka
document.addEventListener("DOMContentLoaded", () => {
  checkStatus();
  loadServices();
  loadAccounts();
});

async function loadAccounts() {
  const summary = document.getElementById("account-summary");

  summary.textContent = "Memeriksa akun Instagram...";

  try {
    const response = await fetch("/api/accounts");
    const data = await response.json();

    if (!response.ok || data.ok === false) {
      throw new Error(data.error || "Gagal membaca akun.");
    }

    const counts = data.counts || data;

    document.getElementById("account-total").textContent =
      counts.total ?? 0;

    document.getElementById("account-active").textContent =
      counts.active ?? 0;

    document.getElementById("account-failed").textContent =
      counts.failed ?? 0;

    document.getElementById("account-unlinked").textContent =
      counts.unlinked ?? 0;

    summary.textContent =
      "Monitoring berhasil diperbarui.";

  } catch (error) {
    summary.textContent =
      "Gagal memuat akun: " + error.message;
  }
}
