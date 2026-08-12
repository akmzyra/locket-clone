import { writable } from "svelte/store";

const stored = typeof localStorage !== "undefined" ? localStorage.getItem("locket_token") : null;

export const token = writable(stored || null);

token.subscribe((value) => {
  if (typeof localStorage === "undefined") return;
  if (value) localStorage.setItem("locket_token", value);
  else localStorage.removeItem("locket_token");
});

export const currentUser = writable(null);

export const route = writable(location.hash.slice(1) || "/login");

window.addEventListener("hashchange", () => {
  route.set(location.hash.slice(1) || "/login");
});

export function navigate(path) {
  location.hash = path;
}
