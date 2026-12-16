// ======================================
// PR SOCIAL COMPANION
// FRONTEND CONTROLLER
// ======================================


// ======================================
// STATUS API
// ======================================

async function checkStatus() {
  const pill = document.getElementById("api-pill");
  const status = document.getElementById("api-status");
  const message = document.getElementById("api-message");

  pill.textContent = "Memeriksa";
  pill.className = "pill neutral";

  try {
    const response = await fetch("/api/status");
    if (!response.ok) throw new Error("HTTP " + response.status);

    const data = await response.json();

    status.textContent = data.connected ? "Merespons" : "Belum terhubung";
    message.textContent = data.message || "";

    pill.textContent = data.connected ? "ONLINE" : "PERIKSA";
    pill.className = "pill " + (data.connected ? "green" : "amber");

  } catch (error) {
    status.textContent = "Tidak tersedia";
    message.textContent = "Tidak dapat menghubungi server dashboard.";
    pill.textContent = "OFFLINE";
    pill.className = "pill amber";
  }
}


// ======================================
// DAFTAR LAYANAN
// ======================================

async function loadServices() {
  const summary = document.getElementById("service-summary");
  const list = document.getElementById("services-list");

  summary.textContent = "Memuat layanan...";
  list.innerHTML = "";

  try {
    const response = await fetch("/api/services");
    if (!response.ok) throw new Error("HTTP " + response.status);

    const data = await response.json();

    if (!data.ok) {
      summary.textContent = data.error || "Data layanan belum tersedia.";
      return;
    }

    summary.textContent =
      `${data.count} layanan diterima dari API.`;

    if (!data.services || !data.services.length) {
      list.textContent = "Belum ada layanan.";
      return;
    }

    for (const service of data.services) {
      const card = document.createElement("div");
      card.className = "service-item";

      const name = document.createElement("b");
      name.textContent = service.name || "Layanan";

      const meta = document.createElement("span");
      meta.textContent = [
        service.platform,
        service.action,
        service.service_id
          ? "ID " + service.service_id
          : ""
      ].filter(Boolean).join(" · ");

      const price = document.createElement("span");
      price.textContent =
        "Reward: " + (service.price ?? "Belum tersedia");

      card.append(name, meta, price);
      list.appendChild(card);
    }

  } catch (error) {
    summary.textContent = "Gagal membaca layanan: " + error.message;
  }
}


// ======================================
// MONITORING AKUN INSTAGRAM
// ======================================

async function loadAccounts() {
  const summary = document.getElementById("account-summary");
  const list = document.getElementById("accounts-list");

  summary.textContent = "Memeriksa akun Instagram...";

  if (list) list.innerHTML = "";

  try {
    const response = await fetch("/api/accounts");
    if (!response.ok) throw new Error("HTTP " + response.status);

    const data = await response.json();

    if (!data.ok) {
      throw new Error(data.error || "Gagal membaca akun.");
    }

    const counts = data.counts || {};

    document.getElementById("account-total").textContent =
      data.total ?? 0;

    document.getElementById("account-active").textContent =
      counts.active ?? 0;

    document.getElementById("account-pending").textContent =
      counts.pending ?? 0;

    document.getElementById("account-failed").textContent =
      counts.failed ?? 0;

    document.getElementById("account-unlinked").textContent =
      counts.unlinked ?? 0;

    summary.textContent =
      `Berhasil membaca ${data.total ?? 0} akun Instagram.`;

    // Tampilkan detail jika API menyediakan data akun
    if (list && Array.isArray(data.accounts)) {

      if (data.accounts.length === 0) {
        list.textContent = "Belum ada detail akun.";
      }

      for (const account of data.accounts) {

        const card = document.createElement("div");
        card.className = "service-item";

        const username = document.createElement("b");
        username.textContent =
          account.username ||
          account.name ||
          "Akun Instagram";

        const meta = document.createElement("span");

        meta.textContent = [
          account.platform || "Instagram",
          account.id ? "ID " + account.id : "",
          account.status || "Status tidak tersedia"
        ].filter(Boolean).join(" · ");

        const tasks = document.createElement("span");
        tasks.textContent =
          "Tugas selesai: " +
          (account.tasks_completed ?? "Belum tersedia");

        card.append(username, meta, tasks);
        list.appendChild(card);
      }
    }

  } catch (error) {
    summary.textContent =
      "Gagal memuat akun: " + error.message;
  }
}


// ======================================
// OTOMATIS SAAT DASHBOARD DIBUKA
// ======================================

document.addEventListener("DOMContentLoaded", () => {
  checkStatus();
  loadServices();
  loadAccounts();
});
