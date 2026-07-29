const RME = {
  token() {
    return localStorage.getItem("rme_token");
  },
  setToken(token) {
    localStorage.setItem("rme_token", token);
  },
  logout() {
    localStorage.removeItem("rme_token");
    localStorage.removeItem("rme_user");
    window.location.href = "/login";
  },
  currentUser() {
    const raw = localStorage.getItem("rme_user");
    return raw ? JSON.parse(raw) : null;
  },
  async api(path, options = {}) {
    const headers = options.headers || {};
    const token = this.token();
    if (token) headers["Authorization"] = `Bearer ${token}`;
    if (options.body && !(options.body instanceof FormData)) {
      headers["Content-Type"] = "application/json";
    }
    const res = await fetch(path, { ...options, headers });
    if (res.status === 401) {
      this.logout();
      throw new Error("Unauthorized");
    }
    if (!res.ok) {
      let detail = res.statusText;
      try {
        const data = await res.json();
        detail = data.detail || JSON.stringify(data);
      } catch (e) {}
      throw new Error(detail);
    }
    if (res.status === 204) return null;
    return res.json();
  },
  requireAuth() {
    if (!this.token()) {
      window.location.href = "/login";
    }
  },
  fmtMoney(value) {
    return new Intl.NumberFormat("id-ID", { style: "currency", currency: "IDR", maximumFractionDigits: 0 }).format(
      value || 0
    );
  },
  fmtDate(value) {
    if (!value) return "-";
    return new Date(value).toLocaleString("id-ID");
  },
};

document.addEventListener("DOMContentLoaded", () => {
  const user = RME.currentUser();
  const userBox = document.getElementById("user-box");
  if (userBox && user) {
    userBox.textContent = `${user.full_name} (${user.role ? user.role.name : "-"})`;
  }
  const logoutBtn = document.getElementById("logout-btn");
  if (logoutBtn) {
    logoutBtn.addEventListener("click", () => RME.logout());
  }
});
