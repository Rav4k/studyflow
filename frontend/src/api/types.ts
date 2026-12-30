export interface ApiError {
  detail: string;
  code: string;
}
export interface Course {
  id: string;
  name: string;
}
export interface NewTask {
  title: string;
  due_at: string;
  course_id: string;
}
export interface Task extends NewTask {
  id: string;
  done: boolean;
}
export interface Summary {
  total: number;
  today: number;
  overdue: number;
  completed: number;
}
export interface Page<T> {
  items: T[];
  total: number;
}
export type Status = "" | "true" | "false";
export type Mode = "task" | "course";
