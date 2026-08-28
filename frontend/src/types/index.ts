export type Role = "student" | "parent" | "admin";

export interface User {
  id: number;
  email: string;
  first_name: string;
  last_name: string;
  role: Role;
  phone_number: string;
  class_level: number | null;
  exam_goal: "waec" | "neco" | "jamb" | "none";
  exam_goal_year: number | null;
  created_at?: string;
}

export interface ClassLevel {
  id: number;
  name: string;
  slug: string;
  order: number;
  description: string;
}

export interface Topic {
  id: number;
  title: string;
  slug: string;
  summary: string;
  order: number;
  is_published: boolean;
  lesson_count: number;
  quiz_count: number;
}

export interface Term {
  id: number;
  name: string;
  order: number;
  topics: Topic[];
}

export interface ClassLevelDetail extends ClassLevel {
  terms: Term[];
}

export interface Lesson {
  id: number;
  topic: number;
  title: string;
  description: string;
  thumbnail_url: string;
  duration_seconds: number;
  order: number;
}

export interface LessonNote {
  id: number;
  title: string;
  file: string;
  uploaded_at: string;
}

export interface LessonDetail extends Lesson {
  notes: LessonNote[];
  playback_url: string | null;
}

export interface Choice {
  id: number;
  text: string;
  order: number;
  is_correct?: boolean;
}

export interface Question {
  id: number;
  topic: number | null;
  text: string;
  image: string | null;
  order: number;
  choices: Choice[];
}

export interface Quiz {
  id: number;
  title: string;
  quiz_type: "topic_quiz" | "mock_exam";
  topic: number | null;
  class_level: number | null;
  exam_board: string;
  exam_year: number | null;
  time_limit_minutes: number;
  question_count: number;
}

export interface QuizDetail extends Omit<Quiz, "question_count"> {
  questions: Question[];
}

export interface QuizAttempt {
  id: number;
  quiz: Quiz;
  started_at: string;
  submitted_at: string | null;
  score: number;
  total_questions: number;
  percentage: number;
  is_submitted: boolean;
  is_expired: boolean;
}

export interface AnswerResult {
  id: number;
  question: Question;
  selected_choice: number | null;
  is_correct: boolean;
  correct_choice: Choice | null;
}

export interface AttemptResult extends QuizAttempt {
  answers: AnswerResult[];
}

export interface LiveClass {
  id: number;
  title: string;
  description: string;
  class_level: number | null;
  topic: number | null;
  scheduled_start: string;
  scheduled_end: string;
  status: "scheduled" | "live" | "ended" | "cancelled";
  recording_url: string;
}

export interface JoinInfo {
  domain: string;
  room_name: string;
  jwt: string | null;
  display_name: string;
}

export interface Plan {
  id: number;
  name: string;
  class_level: number | null;
  price_naira: string;
  duration_days: number;
  description: string;
}

export interface Subscription {
  id: number;
  plan: Plan;
  status: "active" | "expired" | "cancelled";
  start_date: string;
  end_date: string;
  is_active: boolean;
  created_at: string;
}

export interface Payment {
  id: number;
  plan: number;
  reference: string;
  amount_naira: string;
  status: "pending" | "success" | "failed";
  channel: string;
  authorization_url: string;
  created_at: string;
  verified_at: string | null;
}

export interface TopicStat {
  topic_id: number;
  topic_title: string;
  correct: number;
  total: number;
  accuracy: number;
}

export interface Dashboard {
  total_attempts: number;
  average_percentage: number;
  topic_breakdown: TopicStat[];
  strengths: TopicStat[];
  weak_areas: TopicStat[];
  recent_attempts: QuizAttempt[];
}

export interface ParentChildLink {
  id: number;
  student: User;
  created_at: string;
}

export interface Paginated<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}
