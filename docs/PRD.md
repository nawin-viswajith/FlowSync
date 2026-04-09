# FlowSync Product Requirements Document

## 1. Overview

### Product Name
FlowSync

### Product Summary
FlowSync is a standalone health and fitness app designed for a single user who wants one control center for posture resets, hydration, nutrition, biometrics, recovery routines, and AI-assisted daily coaching.

The product is local-first and runs with:

- Backend: Python + FastAPI
- Frontend: Vite + React
- Database: SQLite
- Memory store: ChromaDB
- AI providers: Gemini first, Groq Llama fallback

### Problem Statement
The target user has fragmented health behaviors across the day:

- posture and hydration drift during long work sessions
- food choices logged inconsistently
- biometrics tracked without context
- routines performed without trend visibility
- AI advice that lacks memory of previous behavior

There is no simple standalone app that combines these needs into one personal operating dashboard.

## 2. Goals

### Primary Goals

- Help the user stay consistent with office-hour recovery habits.
- Make meal logging fast enough to use daily.
- Track body recomposition and wellness metrics in one place.
- Provide AI-generated insights grounded in recent and historical data.

### Non-Goals

- Medical diagnosis or treatment recommendations
- Multi-user collaboration
- Insurance, billing, or clinical workflows
- Wearable integrations in v1

## 3. Target User

### Primary Persona
A desk-based adult focused on fat loss, posture correction, joint safety, and sustainable daily habits. The user wants a supportive system, not a social fitness platform.

### User Needs

- Quick logging
- Useful reminders
- Clear progress visibility
- Privacy and local control
- AI suggestions that remember prior patterns

## 4. Product Principles

- Local-first by default
- Safety-first language
- Fast logging beats perfect logging
- Daily usefulness over dashboard complexity
- AI should be grounded in personal data and explicit uncertainty

## 5. Core User Stories

1. As a user, I want to see today’s calorie, water, posture, and routine status in one view.
2. As a user, I want to log a posture reset in a few taps during work hours.
3. As a user, I want to log a meal with text, weight, and an optional photo.
4. As a user, I want the app to estimate calories and protein using AI with a local fallback if no keys are set.
5. As a user, I want to log body metrics such as weight and body fat.
6. As a user, I want to track recovery and grooming routines as daily completions.
7. As a user, I want an AI brief that summarizes what is going well and what to adjust next.

## 6. MVP Scope

### In Scope

- Daily dashboard
- Goal profile editing
- Posture and hydration reset logging
- Food logging with AI analysis
- Biometrics logging
- Routine completion logging
- AI coach brief based on recent data and ChromaDB retrieval
- Browser-based reminder scheduling in the frontend

### Out of Scope For MVP

- OCR from scale images
- Longitudinal scalp photo comparison
- External weather API integration
- Push notification infrastructure beyond browser notifications
- Authentication

## 7. Functional Requirements

### 7.1 Dashboard

- Show calorie budget progress based on logged meals.
- Show water progress against a configurable target.
- Show posture reset completion count for the current day.
- Show latest weight and body fat metrics.
- Show recent food logs, routines, and AI brief.

### 7.2 Goal Profile

- Store user preferences including target weight, calorie budget, water target, office hours, and reminder interval.
- Allow profile updates from the frontend.

### 7.3 Posture Reset Logging

- User can log a reset event with:
  - glute squeeze complete
  - shoulder reset complete
  - core brace complete
  - water amount
  - pain level
- Dashboard should use these logs to derive posture compliance for today.

### 7.4 Food Logging

- User can submit:
  - meal name
  - weight in grams
  - optional notes
  - optional image
- Backend stores the log, uploaded image path, AI estimate, and summary.
- Backend uses Gemini if configured, Groq if Gemini fails or is unavailable, and heuristic estimation as a final fallback.

### 7.5 Biometrics Logging

- User can log:
  - weight
  - body fat percentage
  - muscle mass
  - bone mass
  - notes
- Latest biometrics should appear on the dashboard.

### 7.6 Routine Logging

- User can log routines for categories such as mobility, shoulder prep, hair/skin care, and recovery.
- Dashboard shows today’s completion status.

### 7.7 AI Coach Brief

- Generate a grounded daily summary using:
  - recent food logs
  - recent biometrics
  - recent posture and routine logs
  - similar historical memory retrieved from ChromaDB
- Response should include:
  - today’s wins
  - risks or drift
  - one or two concrete next steps
- AI output must include a safety disclaimer.

## 8. Non-Functional Requirements

- Standalone local execution on a laptop
- Fast response times for dashboard reads
- Robust operation without AI keys
- Data stored locally via SQLite and local uploads
- Clear failure states when external AI providers are unavailable

## 9. Technical Design

### Backend

- FastAPI application with REST endpoints
- SQLAlchemy models backed by SQLite
- ChromaDB persistent client for memory retrieval
- File upload storage for meal photos
- Service layer for AI provider selection and fallback

### Frontend

- Vite + React + TypeScript single-page application
- Dashboard-oriented layout with quick log forms
- Browser Notification API for local reminder prompts
- Fetch-based API client

### AI Strategy

- Provider order:
  1. Gemini
  2. Groq Llama
  3. local heuristic estimator
- Prompting style:
  - supportive
  - concise
  - safety-aware
  - explicit about uncertainty

### ChromaDB Usage

- Store memory documents for meals, biometrics, and routines
- Retrieve similar historical entries during coach brief generation
- Use deterministic local hash embeddings to avoid network-dependent embedding setup

## 10. Data Model

### Tables

- `goal_profiles`
- `posture_checkins`
- `food_logs`
- `biometric_logs`
- `routine_logs`

### Memory Collections

- `meal_memory`
- `biometric_memory`
- `routine_memory`

## 11. API Endpoints

- `GET /api/health`
- `GET /api/goals`
- `PUT /api/goals`
- `GET /api/dashboard`
- `GET /api/posture-checkins`
- `POST /api/posture-checkins`
- `GET /api/food-logs`
- `POST /api/food-logs`
- `GET /api/biometrics`
- `POST /api/biometrics`
- `GET /api/routines`
- `POST /api/routines`
- `GET /api/coach/brief`

## 12. Success Metrics

- User can complete first-time setup in under 5 minutes.
- User can log a posture reset in under 10 seconds.
- User can log a meal in under 30 seconds without an image.
- Dashboard loads with meaningful data even when AI keys are absent.
- AI brief references current-day data and at least one prior relevant pattern when memory exists.

## 13. Risks And Mitigations

- Risk: AI output sounds too medical.
  - Mitigation: strict prompting and disclaimer text.

- Risk: ChromaDB setup becomes brittle.
  - Mitigation: custom deterministic embedding function and graceful fallback behavior.

- Risk: food estimation accuracy varies.
  - Mitigation: use user-provided weight as truth and frame outputs as estimates.

- Risk: frontend reminders fail without permission.
  - Mitigation: reminder module explains permission state and still shows the next scheduled reset.

## 14. Release Plan

### Phase 1

- Backend API
- SQLite models
- ChromaDB memory
- Frontend dashboard shell

### Phase 2

- Logging workflows
- AI analysis and brief generation
- Reminder controls

### Phase 3

- UI polish
- docs and run instructions
- validation checks

## 15. Acceptance Criteria

- The repo contains a runnable FastAPI backend and Vite React frontend.
- The app supports logging posture, meals, biometrics, and routines.
- The app stores data locally in SQLite and ChromaDB.
- The app exposes a profile-driven dashboard and AI-generated brief.
- The app works without configured AI keys using a deterministic fallback path.
