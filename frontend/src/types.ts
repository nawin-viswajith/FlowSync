export interface GoalProfile {
  id: number;
  user_name: string;
  primary_goal: string;
  height_cm: number;
  target_weight_kg: number;
  calorie_budget: number;
  water_target_ml: number;
  office_start: string;
  office_end: string;
  reminder_interval_minutes: number;
  safety_notes: string;
  created_at: string;
  updated_at: string;
}

export interface PostureCheckin {
  id: number;
  logged_at: string;
  glute_squeeze_done: boolean;
  shoulder_reset_done: boolean;
  core_brace_done: boolean;
  water_ml: number;
  pain_level: number;
  notes?: string | null;
}

export interface FoodLog {
  id: number;
  created_at: string;
  meal_name: string;
  weight_grams: number;
  notes?: string | null;
  photo_path?: string | null;
  calories_estimate: number;
  protein_estimate: number;
  confidence: string;
  ai_provider: string;
  ai_summary: string;
}

export interface BiometricLog {
  id: number;
  logged_at: string;
  weight_kg: number;
  body_fat_pct?: number | null;
  muscle_mass_kg?: number | null;
  bone_mass_kg?: number | null;
  notes?: string | null;
}

export interface RoutineLog {
  id: number;
  logged_at: string;
  category: string;
  routine_name: string;
  completed: boolean;
  notes?: string | null;
}

export interface CoachBrief {
  provider: string;
  summary: string;
  disclaimer: string;
  memory_hits: string[];
}

export interface DashboardToday {
  calories_consumed: number;
  calorie_budget: number;
  protein_estimate_g: number;
  water_consumed_ml: number;
  water_target_ml: number;
  posture_resets: number;
  routines_completed: number;
  average_pain_level?: number | null;
  reminder_interval_minutes: number;
  reminder_window: string;
}

export interface DashboardResponse {
  profile: GoalProfile;
  today: DashboardToday;
  latest_biometrics?: BiometricLog | null;
  recent_food_logs: FoodLog[];
  recent_routines: RoutineLog[];
  recent_posture_logs: PostureCheckin[];
  coach_brief: CoachBrief;
  provider_status: Record<string, string>;
}

export interface GoalProfileUpdate {
  user_name: string;
  primary_goal: string;
  height_cm: number;
  target_weight_kg: number;
  calorie_budget: number;
  water_target_ml: number;
  office_start: string;
  office_end: string;
  reminder_interval_minutes: number;
  safety_notes: string;
}

export interface PostureCheckinCreate {
  glute_squeeze_done: boolean;
  shoulder_reset_done: boolean;
  core_brace_done: boolean;
  water_ml: number;
  pain_level: number;
  notes?: string;
}

export interface BiometricLogCreate {
  weight_kg: number;
  body_fat_pct?: number;
  muscle_mass_kg?: number;
  bone_mass_kg?: number;
  notes?: string;
}

export interface RoutineLogCreate {
  category: string;
  routine_name: string;
  completed: boolean;
  notes?: string;
}
