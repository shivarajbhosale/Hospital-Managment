import axios from "axios";

const api = axios.create({ baseURL: "/api" });

api.interceptors.request.use((cfg) => {
  const token = localStorage.getItem("access");
  if (token) cfg.headers.Authorization = `Bearer ${token}`;
  return cfg;
});

api.interceptors.response.use(
  (r) => r,
  (err) => {
    const isLogin = err.config?.url?.includes("auth/token");
    if (err.response?.status === 401 && !isLogin) {
      localStorage.removeItem("access");
      window.location.href = "/login";
    }
    return Promise.reject(err);
  }
);

// Turns a DRF error response into one readable line
export function errorText(err) {
  const d = err.response?.data;
  if (!d) return err.message;
  if (typeof d === "string") return d;
  if (d.detail) return d.detail;
  return Object.entries(d)
    .map(([k, v]) => `${k}: ${Array.isArray(v) ? v.join(" ") : JSON.stringify(v)}`)
    .join(" | ");
}

// Fetches a PDF with the auth header and saves it
export async function downloadPdf(path, filename) {
  const res = await api.get(path, { responseType: "blob" });
  const url = URL.createObjectURL(res.data);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
}

export default api;
