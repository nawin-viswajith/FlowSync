import { FormEvent, useEffect, useMemo, useState } from 'react';

import { api } from './api';
import type {
  BiometricLogCreate,
  DashboardResponse,
  GoalProfile,
  GoalProfileUpdate,
  PostureCheckinCreate,
  RoutineLogCreate,
} from './types';

const routineSuggestions = [
  { category: 'mobility', routine_name: 'Glute bridge reset' },
  { category: 'stability', routine_name: 'Shoulder external rotations' },
  { category: 'recovery', routine_name: 'Post-lunch walk' },
  { category: 'surface', routine_name: 'Hair and skin routine' },
];

const defaultPostureForm: PostureCheckinCreate = {
  glute_squeeze_done: true,
  shoulder_reset_done: true,
  core_brace_done: true,
  water_ml: 250,
  pain_level: 2,
  notes: '',
};

const defaultBiometricForm: BiometricLogCreate = {
  weight_kg: 98,
  body_fat_pct: 24,
  muscle_mass_kg: 36,
  bone_mass_kg: 3,
  notes: '',
};

const defaultRoutineForm: RoutineLogCreate = {
  category: 'mobility',
  routine_name: 'Glute bridge reset',
  completed: true,
  notes: '',
};

function mapProfileToForm(profile: GoalProfile): GoalProfileUpdate {
  return {
    user_name: profile.user_name,
    primary_goal: profile.primary_goal,
    height_cm: profile.height_cm,
    target_weight_kg: profile.target_weight_kg,
    calorie_budget: profile.calorie_budget,
    water_target_ml: profile.water_target_ml,
    office_start: profile.office_start,
    office_end: profile.office_end,
    reminder_interval_minutes: profile.reminder_interval_minutes,
    safety_notes: profile.safety_notes,
  };
}

function parseTimeToMinutes(value: string): number {
  const [hours, minutes] = value.split(':').map(Number);
  return hours * 60 + minutes;
}

function formatMinutes(total: number): string {
  const hours = Math.floor(total / 60)
    .toString()
    .padStart(2, '0');
  const minutes = (total % 60).toString().padStart(2, '0');
  return `${hours}:${minutes}`;
}

function getReminderInfo(profile: GoalProfileUpdate | null) {
  if (!profile) {
    return { nextLabel: 'Set your office hours to enable reminders.', dueKey: null as string | null };
  }

  const start = parseTimeToMinutes(profile.office_start);
  const end = parseTimeToMinutes(profile.office_end);
  const interval = profile.reminder_interval_minutes;
  const now = new Date();
  const current = now.getHours() * 60 + now.getMinutes();

  if (current < start) {
    return {
      nextLabel: `Next reset at ${formatMinutes(start)}`,
      dueKey: null as string | null,
    };
  }

  if (current > end) {
    return {
      nextLabel: 'Reminder window complete for today.',
      dueKey: null as string | null,
    };
  }

  let lastSlot = start;
  let nextSlot = end;
  for (let slot = start; slot <= end; slot += interval) {
    if (slot <= current) {
      lastSlot = slot;
    }
    if (slot > current) {
      nextSlot = slot;
      break;
    }
  }

  const dueKey = current === lastSlot ? `${now.toDateString()}-${lastSlot}` : null;
  const nextLabel = nextSlot > current ? `Next reset at ${formatMinutes(nextSlot)}` : 'This is the last reminder block today.';
  return { nextLabel, dueKey };
}

function formatTimestamp(value: string): string {
  return new Intl.DateTimeFormat(undefined, {
    month: 'short',
    day: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  }).format(new Date(value));
}

function ProgressBar({ value }: { value: number }) {
  return (
    <div className="progress-shell" aria-hidden="true">
      <div className="progress-fill" style={{ width: `${Math.max(0, Math.min(value, 100))}%` }} />
    </div>
  );
}

function MetricCard({
  label,
  value,
  hint,
  progress,
}: {
  label: string;
  value: string;
  hint: string;
  progress: number;
}) {
  return (
    <article className="metric-card fade-in">
      <p className="metric-label">{label}</p>
      <h3>{value}</h3>
      <ProgressBar value={progress} />
      <p className="metric-hint">{hint}</p>
    </article>
  );
}

export default function App() {
  const [dashboard, setDashboard] = useState<DashboardResponse | null>(null);
  const [goalForm, setGoalForm] = useState<GoalProfileUpdate | null>(null);
  const [postureForm, setPostureForm] = useState<PostureCheckinCreate>(defaultPostureForm);
  const [foodName, setFoodName] = useState('Chicken bowl');
  const [foodWeight, setFoodWeight] = useState(350);
  const [foodNotes, setFoodNotes] = useState('Lunch after office standup');
  const [foodPhoto, setFoodPhoto] = useState<File | null>(null);
  const [biometricForm, setBiometricForm] = useState<BiometricLogCreate>(defaultBiometricForm);
  const [routineForm, setRoutineForm] = useState<RoutineLogCreate>(defaultRoutineForm);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [remindersEnabled, setRemindersEnabled] = useState<boolean>(() => localStorage.getItem('flowsync-reminders') === 'enabled');
  const [notificationState, setNotificationState] = useState<string>(() => {
    if (typeof Notification === 'undefined') {
      return 'unsupported';
    }
    return Notification.permission;
  });
  const [reminderLabel, setReminderLabel] = useState('');

  async function refreshDashboard() {
    setError(null);
    setLoading(true);
    try {
      const data = await api.getDashboard();
      setDashboard(data);
      setGoalForm(mapProfileToForm(data.profile));
      setReminderLabel(getReminderInfo(mapProfileToForm(data.profile)).nextLabel);
    } catch (refreshError) {
      setError(refreshError instanceof Error ? refreshError.message : 'Unable to load FlowSync.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void refreshDashboard();
  }, []);

  useEffect(() => {
    const info = getReminderInfo(goalForm);
    setReminderLabel(info.nextLabel);

    const intervalId = window.setInterval(() => {
      const nextInfo = getReminderInfo(goalForm);
      setReminderLabel(nextInfo.nextLabel);

      if (
        remindersEnabled &&
        nextInfo.dueKey &&
        typeof Notification !== 'undefined' &&
        Notification.permission === 'granted'
      ) {
        const lastKey = localStorage.getItem('flowsync-last-reminder');
        if (lastKey !== nextInfo.dueKey) {
          new Notification('FlowSync reset block', {
            body: 'Glute squeeze, shoulder reset, core brace, and a glass of water.',
          });
          localStorage.setItem('flowsync-last-reminder', nextInfo.dueKey);
        }
      }
    }, 30000);

    return () => window.clearInterval(intervalId);
  }, [goalForm, remindersEnabled]);

  const calorieProgress = useMemo(() => {
    if (!dashboard) {
      return 0;
    }
    return (dashboard.today.calories_consumed / dashboard.today.calorie_budget) * 100;
  }, [dashboard]);

  const waterProgress = useMemo(() => {
    if (!dashboard) {
      return 0;
    }
    return (dashboard.today.water_consumed_ml / dashboard.today.water_target_ml) * 100;
  }, [dashboard]);

  const routineProgress = useMemo(() => {
    if (!dashboard) {
      return 0;
    }
    return (dashboard.today.routines_completed / 4) * 100;
  }, [dashboard]);

  const postureProgress = useMemo(() => {
    if (!dashboard) {
      return 0;
    }
    return (dashboard.today.posture_resets / 6) * 100;
  }, [dashboard]);

  async function handleGoalSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!goalForm) {
      return;
    }
    setSubmitting('goals');
    setError(null);
    try {
      await api.updateGoals(goalForm);
      await refreshDashboard();
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : 'Unable to update goals.');
    } finally {
      setSubmitting(null);
    }
  }

  async function handlePostureSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSubmitting('posture');
    setError(null);
    try {
      await api.createPostureCheckin(postureForm);
      setPostureForm(defaultPostureForm);
      await refreshDashboard();
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : 'Unable to save reset log.');
    } finally {
      setSubmitting(null);
    }
  }

  async function handleFoodSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSubmitting('food');
    setError(null);
    try {
      const formData = new FormData();
      formData.append('meal_name', foodName);
      formData.append('weight_grams', String(foodWeight));
      formData.append('notes', foodNotes);
      if (foodPhoto) {
        formData.append('photo', foodPhoto);
      }
      await api.createFoodLog(formData);
      setFoodName('Chicken bowl');
      setFoodWeight(350);
      setFoodNotes('');
      setFoodPhoto(null);
      await refreshDashboard();
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : 'Unable to save food log.');
    } finally {
      setSubmitting(null);
    }
  }

  async function handleBiometricSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSubmitting('biometrics');
    setError(null);
    try {
      await api.createBiometricLog(biometricForm);
      setBiometricForm(defaultBiometricForm);
      await refreshDashboard();
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : 'Unable to save biometric log.');
    } finally {
      setSubmitting(null);
    }
  }

  async function handleRoutineSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSubmitting('routine');
    setError(null);
    try {
      await api.createRoutineLog(routineForm);
      setRoutineForm(defaultRoutineForm);
      await refreshDashboard();
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : 'Unable to save routine log.');
    } finally {
      setSubmitting(null);
    }
  }

  async function requestNotifications() {
    if (typeof Notification === 'undefined') {
      setNotificationState('unsupported');
      return;
    }
    const permission = await Notification.requestPermission();
    setNotificationState(permission);
  }

  function toggleReminders() {
    const nextValue = !remindersEnabled;
    setRemindersEnabled(nextValue);
    localStorage.setItem('flowsync-reminders', nextValue ? 'enabled' : 'disabled');
  }

  if (loading || !dashboard || !goalForm) {
    return (
      <div className="loading-screen">
        <div className="loading-card fade-in">
          <p className="eyebrow">FlowSync</p>
          <h1>Loading your health ops dashboard...</h1>
          <p>Spinning up local metrics, memory, and coaching context.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="page-shell">
      <div className="ambient ambient-a" />
      <div className="ambient ambient-b" />
      <main className="app-shell">
        <section className="hero-card fade-in stagger-1">
          <div>
            <p className="eyebrow">Standalone Health Ops Dashboard</p>
            <h1>FlowSync</h1>
            <p className="hero-copy">
              A local-first control center for posture resets, meal tracking, biometrics, routines, and grounded AI coaching.
            </p>
          </div>
          <div className="hero-side">
            <span className="badge accent">Coach: {dashboard.coach_brief.provider}</span>
            <span className="badge">Window: {dashboard.today.reminder_window}</span>
            <span className="badge">Goal: {dashboard.profile.primary_goal}</span>
          </div>
        </section>

        {error ? <div className="error-banner fade-in">{error}</div> : null}

        <section className="metrics-grid stagger-2">
          <MetricCard
            label="Calorie Budget"
            value={`${dashboard.today.calories_consumed} / ${dashboard.today.calorie_budget} kcal`}
            hint={`${dashboard.today.protein_estimate_g}g protein logged today`}
            progress={calorieProgress}
          />
          <MetricCard
            label="Hydration"
            value={`${dashboard.today.water_consumed_ml} / ${dashboard.today.water_target_ml} ml`}
            hint="Logged through posture reset blocks"
            progress={waterProgress}
          />
          <MetricCard
            label="Posture Resets"
            value={`${dashboard.today.posture_resets} blocks`}
            hint={`Reminder cadence: every ${dashboard.today.reminder_interval_minutes} min`}
            progress={postureProgress}
          />
          <MetricCard
            label="Routines"
            value={`${dashboard.today.routines_completed} completed`}
            hint={`Average pain: ${dashboard.today.average_pain_level ?? 'n/a'}`}
            progress={routineProgress}
          />
        </section>

        <section className="two-column stagger-3">
          <div className="stack">
            <section className="panel">
              <div className="section-head">
                <div>
                  <p className="eyebrow">Profile</p>
                  <h2>Daily Control Settings</h2>
                </div>
              </div>
              <form className="form-grid" onSubmit={handleGoalSubmit}>
                <label>
                  Name
                  <input
                    value={goalForm.user_name}
                    onChange={(event) => setGoalForm({ ...goalForm, user_name: event.target.value })}
                  />
                </label>
                <label>
                  Height (cm)
                  <input
                    type="number"
                    value={goalForm.height_cm}
                    onChange={(event) => setGoalForm({ ...goalForm, height_cm: Number(event.target.value) })}
                  />
                </label>
                <label className="span-2">
                  Primary goal
                  <input
                    value={goalForm.primary_goal}
                    onChange={(event) => setGoalForm({ ...goalForm, primary_goal: event.target.value })}
                  />
                </label>
                <label>
                  Target weight (kg)
                  <input
                    type="number"
                    step="0.1"
                    value={goalForm.target_weight_kg}
                    onChange={(event) => setGoalForm({ ...goalForm, target_weight_kg: Number(event.target.value) })}
                  />
                </label>
                <label>
                  Calorie budget
                  <input
                    type="number"
                    value={goalForm.calorie_budget}
                    onChange={(event) => setGoalForm({ ...goalForm, calorie_budget: Number(event.target.value) })}
                  />
                </label>
                <label>
                  Water target (ml)
                  <input
                    type="number"
                    value={goalForm.water_target_ml}
                    onChange={(event) => setGoalForm({ ...goalForm, water_target_ml: Number(event.target.value) })}
                  />
                </label>
                <label>
                  Reminder interval
                  <input
                    type="number"
                    value={goalForm.reminder_interval_minutes}
                    onChange={(event) => setGoalForm({ ...goalForm, reminder_interval_minutes: Number(event.target.value) })}
                  />
                </label>
                <label>
                  Office start
                  <input
                    type="time"
                    value={goalForm.office_start}
                    onChange={(event) => setGoalForm({ ...goalForm, office_start: event.target.value })}
                  />
                </label>
                <label>
                  Office end
                  <input
                    type="time"
                    value={goalForm.office_end}
                    onChange={(event) => setGoalForm({ ...goalForm, office_end: event.target.value })}
                  />
                </label>
                <label className="span-2">
                  Safety notes
                  <textarea
                    rows={3}
                    value={goalForm.safety_notes}
                    onChange={(event) => setGoalForm({ ...goalForm, safety_notes: event.target.value })}
                  />
                </label>
                <button className="primary-button span-2" disabled={submitting === 'goals'} type="submit">
                  {submitting === 'goals' ? 'Saving...' : 'Save profile settings'}
                </button>
              </form>
            </section>

            <section className="panel">
              <div className="section-head">
                <div>
                  <p className="eyebrow">Reset Logger</p>
                  <h2>Office Hour Recovery Block</h2>
                </div>
                <span className="badge accent">{reminderLabel}</span>
              </div>
              <form className="form-grid compact" onSubmit={handlePostureSubmit}>
                <div className="checkbox-row span-2">
                  <label>
                    <input
                      checked={postureForm.glute_squeeze_done}
                      type="checkbox"
                      onChange={(event) =>
                        setPostureForm({ ...postureForm, glute_squeeze_done: event.target.checked })
                      }
                    />
                    Glute squeeze
                  </label>
                  <label>
                    <input
                      checked={postureForm.shoulder_reset_done}
                      type="checkbox"
                      onChange={(event) =>
                        setPostureForm({ ...postureForm, shoulder_reset_done: event.target.checked })
                      }
                    />
                    Shoulder reset
                  </label>
                  <label>
                    <input
                      checked={postureForm.core_brace_done}
                      type="checkbox"
                      onChange={(event) =>
                        setPostureForm({ ...postureForm, core_brace_done: event.target.checked })
                      }
                    />
                    Core brace
                  </label>
                </div>
                <label>
                  Water logged (ml)
                  <input
                    type="number"
                    value={postureForm.water_ml}
                    onChange={(event) => setPostureForm({ ...postureForm, water_ml: Number(event.target.value) })}
                  />
                </label>
                <label>
                  Pain level
                  <input
                    type="range"
                    min="0"
                    max="10"
                    value={postureForm.pain_level}
                    onChange={(event) => setPostureForm({ ...postureForm, pain_level: Number(event.target.value) })}
                  />
                  <span className="slider-value">{postureForm.pain_level} / 10</span>
                </label>
                <label className="span-2">
                  Notes
                  <textarea
                    rows={2}
                    value={postureForm.notes}
                    onChange={(event) => setPostureForm({ ...postureForm, notes: event.target.value })}
                  />
                </label>
                <button className="primary-button span-2" disabled={submitting === 'posture'} type="submit">
                  {submitting === 'posture' ? 'Logging...' : 'Log reset block'}
                </button>
              </form>
            </section>

            <section className="panel">
              <div className="section-head">
                <div>
                  <p className="eyebrow">Biometrics</p>
                  <h2>Body Trend Snapshot</h2>
                </div>
                {dashboard.latest_biometrics ? (
                  <span className="badge">Latest: {dashboard.latest_biometrics.weight_kg} kg</span>
                ) : null}
              </div>
              <form className="form-grid" onSubmit={handleBiometricSubmit}>
                <label>
                  Weight (kg)
                  <input
                    type="number"
                    step="0.1"
                    value={biometricForm.weight_kg}
                    onChange={(event) => setBiometricForm({ ...biometricForm, weight_kg: Number(event.target.value) })}
                  />
                </label>
                <label>
                  Body fat %
                  <input
                    type="number"
                    step="0.1"
                    value={biometricForm.body_fat_pct ?? ''}
                    onChange={(event) => setBiometricForm({ ...biometricForm, body_fat_pct: Number(event.target.value) })}
                  />
                </label>
                <label>
                  Muscle mass (kg)
                  <input
                    type="number"
                    step="0.1"
                    value={biometricForm.muscle_mass_kg ?? ''}
                    onChange={(event) => setBiometricForm({ ...biometricForm, muscle_mass_kg: Number(event.target.value) })}
                  />
                </label>
                <label>
                  Bone mass (kg)
                  <input
                    type="number"
                    step="0.1"
                    value={biometricForm.bone_mass_kg ?? ''}
                    onChange={(event) => setBiometricForm({ ...biometricForm, bone_mass_kg: Number(event.target.value) })}
                  />
                </label>
                <label className="span-2">
                  Notes
                  <textarea
                    rows={2}
                    value={biometricForm.notes}
                    onChange={(event) => setBiometricForm({ ...biometricForm, notes: event.target.value })}
                  />
                </label>
                <button className="primary-button span-2" disabled={submitting === 'biometrics'} type="submit">
                  {submitting === 'biometrics' ? 'Saving...' : 'Save biometric log'}
                </button>
              </form>
            </section>
          </div>

          <div className="stack">
            <section className="panel">
              <div className="section-head">
                <div>
                  <p className="eyebrow">Food Logger</p>
                  <h2>Meal + Weight + Optional Photo</h2>
                </div>
                <span className="badge accent">Gemini to Groq to heuristic</span>
              </div>
              <form className="form-grid" onSubmit={handleFoodSubmit}>
                <label className="span-2">
                  Meal name
                  <input value={foodName} onChange={(event) => setFoodName(event.target.value)} />
                </label>
                <label>
                  Weight (g)
                  <input
                    type="number"
                    value={foodWeight}
                    onChange={(event) => setFoodWeight(Number(event.target.value))}
                  />
                </label>
                <label>
                  Photo
                  <input
                    type="file"
                    accept="image/*"
                    onChange={(event) => setFoodPhoto(event.target.files?.[0] ?? null)}
                  />
                </label>
                <label className="span-2">
                  Notes
                  <textarea rows={3} value={foodNotes} onChange={(event) => setFoodNotes(event.target.value)} />
                </label>
                <button className="primary-button span-2" disabled={submitting === 'food'} type="submit">
                  {submitting === 'food' ? 'Analyzing...' : 'Log meal'}
                </button>
              </form>
            </section>

            <section className="panel">
              <div className="section-head">
                <div>
                  <p className="eyebrow">Routine Tracker</p>
                  <h2>Recovery and Grooming Completion</h2>
                </div>
              </div>
              <div className="quick-picks">
                {routineSuggestions.map((item) => (
                  <button
                    key={item.routine_name}
                    className="chip-button"
                    type="button"
                    onClick={() => setRoutineForm({ ...routineForm, category: item.category, routine_name: item.routine_name })}
                  >
                    {item.routine_name}
                  </button>
                ))}
              </div>
              <form className="form-grid compact" onSubmit={handleRoutineSubmit}>
                <label>
                  Category
                  <input
                    value={routineForm.category}
                    onChange={(event) => setRoutineForm({ ...routineForm, category: event.target.value })}
                  />
                </label>
                <label>
                  Routine name
                  <input
                    value={routineForm.routine_name}
                    onChange={(event) => setRoutineForm({ ...routineForm, routine_name: event.target.value })}
                  />
                </label>
                <label className="span-2 inline-toggle">
                  <input
                    checked={routineForm.completed}
                    type="checkbox"
                    onChange={(event) => setRoutineForm({ ...routineForm, completed: event.target.checked })}
                  />
                  Mark as completed
                </label>
                <label className="span-2">
                  Notes
                  <textarea
                    rows={2}
                    value={routineForm.notes}
                    onChange={(event) => setRoutineForm({ ...routineForm, notes: event.target.value })}
                  />
                </label>
                <button className="primary-button span-2" disabled={submitting === 'routine'} type="submit">
                  {submitting === 'routine' ? 'Saving...' : 'Log routine'}
                </button>
              </form>
            </section>

            <section className="panel reminder-panel">
              <div className="section-head">
                <div>
                  <p className="eyebrow">Browser Reminders</p>
                  <h2>Local Standalone Prompting</h2>
                </div>
                <span className="badge">{notificationState}</span>
              </div>
              <p className="muted">
                Keep FlowSync open during office hours and use browser notifications for gentle reset prompts.
              </p>
              <div className="button-row">
                <button className="primary-button" type="button" onClick={requestNotifications}>
                  Enable notification permission
                </button>
                <button className="secondary-button" type="button" onClick={toggleReminders}>
                  {remindersEnabled ? 'Pause reminders' : 'Resume reminders'}
                </button>
              </div>
              <div className="provider-list">
                {Object.entries(dashboard.provider_status).map(([key, value]) => (
                  <span key={key} className="badge subdued">
                    {key}: {value}
                  </span>
                ))}
              </div>
            </section>
          </div>
        </section>

        <section className="insight-grid stagger-4">
          <article className="panel coach-panel">
            <div className="section-head">
              <div>
                <p className="eyebrow">AI Brief</p>
                <h2>Grounded Daily Guidance</h2>
              </div>
            </div>
            <p className="coach-copy">{dashboard.coach_brief.summary}</p>
            <p className="disclaimer">{dashboard.coach_brief.disclaimer}</p>
            <div className="memory-list">
              {dashboard.coach_brief.memory_hits.length ? (
                dashboard.coach_brief.memory_hits.map((hit) => (
                  <div key={hit} className="memory-item">
                    {hit}
                  </div>
                ))
              ) : (
                <div className="memory-item muted">Memory retrieval will start filling in once you add more logs.</div>
              )}
            </div>
          </article>

          <article className="panel timeline-panel">
            <div className="section-head">
              <div>
                <p className="eyebrow">Recent Activity</p>
                <h2>Meals, resets, and routines</h2>
              </div>
            </div>
            <div className="timeline-columns">
              <div>
                <h3>Meals</h3>
                {dashboard.recent_food_logs.length ? (
                  dashboard.recent_food_logs.map((item) => (
                    <div key={item.id} className="timeline-item">
                      <strong>{item.meal_name}</strong>
                      <span>{item.weight_grams}g • {item.calories_estimate} kcal</span>
                      <small>{formatTimestamp(item.created_at)}</small>
                    </div>
                  ))
                ) : (
                  <p className="muted">No meals logged yet.</p>
                )}
              </div>
              <div>
                <h3>Resets</h3>
                {dashboard.recent_posture_logs.length ? (
                  dashboard.recent_posture_logs.map((item) => (
                    <div key={item.id} className="timeline-item">
                      <strong>Pain {item.pain_level}/10</strong>
                      <span>{item.water_ml}ml water • glutes {item.glute_squeeze_done ? 'on' : 'off'}</span>
                      <small>{formatTimestamp(item.logged_at)}</small>
                    </div>
                  ))
                ) : (
                  <p className="muted">No reset blocks logged yet.</p>
                )}
              </div>
              <div>
                <h3>Routines</h3>
                {dashboard.recent_routines.length ? (
                  dashboard.recent_routines.map((item) => (
                    <div key={item.id} className="timeline-item">
                      <strong>{item.routine_name}</strong>
                      <span>{item.category} • {item.completed ? 'done' : 'pending'}</span>
                      <small>{formatTimestamp(item.logged_at)}</small>
                    </div>
                  ))
                ) : (
                  <p className="muted">No routines logged yet.</p>
                )}
              </div>
            </div>
          </article>
        </section>
      </main>
    </div>
  );
}

