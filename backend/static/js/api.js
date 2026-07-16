/**
 * Thin wrapper around fetch() that automatically attaches the JWT
 * (stored in localStorage after login) as a Bearer token, and retries
 * once via /api/auth/refresh on a 401.
 */
const API = {
  base: "/api",

  async request(path, { method = "GET", body = null, isForm = false } = {}) {
    const doFetch = () => {
      const headers = {};
      if (!isForm) headers["Content-Type"] = "application/json";
      const token = localStorage.getItem("access_token");
      if (token) headers["Authorization"] = `Bearer ${token}`;

      return fetch(this.base + path, {
        method,
        headers,
        credentials: "include",
        body: body ? (isForm ? body : JSON.stringify(body)) : null,
      });
    };

    let res = await doFetch();

    if (res.status === 401) {
      const refreshRes = await fetch(this.base + "/auth/refresh", {
        method: "POST",
        credentials: "include",
      });
      if (refreshRes.ok) {
        const data = await refreshRes.json();
        localStorage.setItem("access_token", data.access_token);
        res = await doFetch();
      } else {
        localStorage.removeItem("access_token");
        window.location.href = "/login";
        return null;
      }
    }
    return res;
  },

  get(path) { return this.request(path); },
  post(path, body) { return this.request(path, { method: "POST", body }); },
  put(path, body) { return this.request(path, { method: "PUT", body }); },
  del(path) { return this.request(path, { method: "DELETE" }); },

  async json(path, opts) {
    const res = await this.request(path, opts);
    if (!res) return null;
    if (!res.ok) {
      const err = await res.json().catch(() => ({ error: "Request failed" }));
      throw new Error(err.error || err.message || "Request failed");
    }
    return res.json();
  },
};
