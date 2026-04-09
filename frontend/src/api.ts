import type {
  BiometricLog,
  BiometricLogCreate,
  DashboardResponse,
  GoalProfile,
  GoalProfileUpdate,
  PostureCheckin,
  PostureCheckinCreate,
  RoutineLog,
  RoutineLogCreate,
  FoodLog,
  CoachBrief,
} from './types';

const API_BASE = import.meta.env.VITE_API_BASE ?? 'http://localhost:8000';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      ...(init?.body instanceof FormData ? {} : { 'Content-Type': 'application/json' }),
      ...(init?.headers ?? {}),
    },
    ...init,
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `Request failed with status ${response.status}`);
  }

  return (await response.json()) as T;
}

export const api = {
  getDashboard: () => request<DashboardResponse>('/api/dashboard'),
  getGoals: () => request<GoalProfile>('/api/goals'),
  updateGoals: (payload: GoalProfileUpdate) =>
    request<GoalProfile>('/api/goals', {
      method: 'PUT',
      body: JSON.stringify(payload),
    }),
  createPostureCheckin: (payload: PostureCheckinCreate) =>
    request<PostureCheckin>('/api/posture-checkins', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  createBiometricLog: (payload: BiometricLogCreate) =>
    request<BiometricLog>('/api/biometrics', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  createRoutineLog: (payload: RoutineLogCreate) =>
    request<RoutineLog>('/api/routines', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  createFoodLog: (payload: FormData) =>
    request<FoodLog>('/api/food-logs', {
      method: 'POST',
      body: payload,
    }),
  getCoachBrief: () => request<CoachBrief>('/api/coach/brief'),
};
