const BASE = "/api/todos";

async function request(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json", ...options.headers },
    ...options,
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.error || data.details?.title?.[0] || `Request failed (${res.status})`);
  }
  return data;
}

export async function fetchTodos(filter) {
  const params = filter !== undefined ? `?completed=${filter}` : "";
  return request(`${BASE}${params}`);
}

export async function fetchTodo(id) {
  return request(`${BASE}/${id}`);
}

export async function createTodo(payload) {
  return request(BASE, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function updateTodo(id, payload) {
  return request(`${BASE}/${id}`, {
    method: "PUT",
    body: JSON.stringify(payload),
  });
}

export async function patchTodo(id, payload) {
  return request(`${BASE}/${id}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export async function toggleTodo(id) {
  return request(`${BASE}/${id}/toggle`, { method: "PATCH" });
}

export async function deleteTodo(id) {
  return request(`${BASE}/${id}`, { method: "DELETE" });
}