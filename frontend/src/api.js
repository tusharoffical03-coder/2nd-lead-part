import axios from "axios";

const API_BASE = "/api";

const api = axios.create({
  baseURL: API_BASE,
  timeout: 120000,
  headers: { "Content-Type": "application/json" },
});

// Stats
export const getStats = () => api.get("/stats").then((r) => r.data);

// Leads
export const getLeads = (params = {}) =>
  api.get("/leads", { params }).then((r) => r.data);
export const getLead = (id) => api.get(`/leads/${id}`).then((r) => r.data);
export const updateLead = (id, data) =>
  api.put(`/leads/${id}`, data).then((r) => r.data);
export const deleteLead = (id) =>
  api.delete(`/leads/${id}`).then((r) => r.data);

// Hunter (Real Google Maps Scraping)
export const startHunt = (data) => api.post("/hunt", data).then((r) => r.data);

// Auditor
export const auditLead = (id) => api.post(`/audit/${id}`).then((r) => r.data);
export const auditAllLeads = () => api.post("/audit/all").then((r) => r.data);

// Closer
export const generateOutreach = (id) =>
  api.post(`/outreach/${id}`).then((r) => r.data);
export const generateBulkOutreach = () =>
  api.post("/outreach/bulk").then((r) => r.data);

// Chat
export const sendChat = (data) => api.post("/chat", data).then((r) => r.data);
export const getChatHistory = (sessionId) =>
  api.get(`/chat/history/${sessionId}`).then((r) => r.data);
export const clearChatHistory = (sessionId) =>
  api.post(`/chat/clear/${sessionId}`).then((r) => r.data);

// Map
export const getMapLeads = () => api.get("/map/leads").then((r) => r.data);

// Export
export const exportCSV = (params = {}) => {
  const query = new URLSearchParams(params).toString();
  window.open(`${API_BASE}/export/csv?${query}`, "_blank");
};

// Cities & Niches
export const getCities = () => api.get("/cities").then((r) => r.data);
export const getNiches = () => api.get("/niches").then((r) => r.data);

export default api;
