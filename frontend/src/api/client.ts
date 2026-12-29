// Сгенерировано npm run generate из docs/openapi.json.
import type { components, operations } from "./types";
import { request } from "./http";
type Schema = components["schemas"];

export function getHealth(signal?: AbortSignal) {
  return request<Schema["Health"]>("GET", "/api/health", { signal });
}

export function postCourses(body: Schema["CourseCreate"], signal?: AbortSignal) {
  return request<Schema["Course"]>("POST", "/api/courses", { body, signal });
}

export function getCourses(query: operations["get_courses"]["parameters"]["query"], signal?: AbortSignal) {
  return request<Schema["Course"][]>("GET", "/api/courses", { query, signal });
}

export function postTasks(body: Schema["TaskCreate"], signal?: AbortSignal) {
  return request<Schema["Task"]>("POST", "/api/tasks", { body, signal });
}

export function getTasks(query: operations["get_tasks"]["parameters"]["query"], signal?: AbortSignal) {
  return request<Schema["Task"][]>("GET", "/api/tasks", { query, signal });
}

export function patchTasks(task_id: operations["patch_tasks"]["parameters"]["path"]["task_id"], body: Schema["TaskUpdate"], signal?: AbortSignal) {
  return request<Schema["Task"]>("PATCH", "/api/tasks/" + encodeURIComponent(task_id), { body, signal });
}

export function getTask(task_id: operations["get_task"]["parameters"]["path"]["task_id"], signal?: AbortSignal) {
  return request<Schema["Task"]>("GET", "/api/tasks/" + encodeURIComponent(task_id), { signal });
}

export function deleteTask(task_id: operations["delete_task"]["parameters"]["path"]["task_id"], signal?: AbortSignal) {
  return request<void>("DELETE", "/api/tasks/" + encodeURIComponent(task_id), { signal });
}

export function getSummary(query: operations["get_summary"]["parameters"]["query"], signal?: AbortSignal) {
  return request<Schema["Summary"]>("GET", "/api/summary", { query, signal });
}

export function getReadiness(signal?: AbortSignal) {
  return request<Schema["Ready"]>("GET", "/api/health/ready", { signal });
}
