import { getCourses } from "./client";
import type { components, operations } from "./types";

type Models = components["schemas"];
export type Course = Models["Course"];
export type Task = Models["Task"];
export type NewTask = Models["TaskCreate"];
export type Summary = Models["Summary"];
export type Filters = NonNullable<operations["get_tasks"]["parameters"]["query"]>;
export const pageSize = 20;

export async function loadCourses(signal: AbortSignal) {
  const items: Course[] = [];
  while (true) {
    const { data, total } = await getCourses({ limit: 100, offset: items.length }, signal);
    items.push(...data);
    if (!data.length || items.length >= total) return items;
  }
}
