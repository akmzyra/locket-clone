import { token as tokenStore } from "./stores.js";
import { get } from "svelte/store";

const BASE = "/api";

class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

async function request(path, { method = "GET", body, isForm = false } = {}) {
  const headers = {};
  const tok = get(tokenStore);
  if (tok) headers["Authorization"] = `Bearer ${tok}`;
  if (!isForm && body !== undefined) headers["Content-Type"] = "application/json";

  const res = await fetch(`${BASE}${path}`, {
    method,
    headers,
    body: body === undefined ? undefined : isForm ? body : JSON.stringify(body),
  });

  if (res.status === 204) return null;

  let data = null;
  try {
    data = await res.json();
  } catch {
    // no body
  }

  if (!res.ok) {
    const message = data?.detail || `Request failed (${res.status})`;
    throw new ApiError(message, res.status);
  }

  return data;
}

export const api = {
  register: (payload) => request("/auth/register", { method: "POST", body: payload }),
  login: (payload) => request("/auth/login", { method: "POST", body: payload }),
  me: () => request("/users/me"),
  user: (username) => request(`/users/${username}`),

  feed: () => request("/photos/feed"),
  uploadPhoto: (formData) => request("/photos", { method: "POST", body: formData, isForm: true }),
  deletePhoto: (id) => request(`/photos/${id}`, { method: "DELETE" }),
  comment: (photoId, body) => request(`/photos/${photoId}/comments`, { method: "POST", body: { body } }),
  react: (photoId, emoji) => request(`/photos/${photoId}/reaction`, { method: "PUT", body: { emoji } }),
  unreact: (photoId) => request(`/photos/${photoId}/reaction`, { method: "DELETE" }),

  friends: () => request("/friends"),
  incomingRequests: () => request("/friends/requests/incoming"),
  sendFriendRequest: (username) => request("/friends/requests", { method: "POST", body: { username } }),
  respondToRequest: (id, action) => request(`/friends/requests/${id}`, { method: "POST", body: { action } }),
  removeFriend: (username) => request(`/friends/${username}`, { method: "DELETE" }),
};

export { ApiError };
