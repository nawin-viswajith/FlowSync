This is the **Revised Architecture Blueprint** for **FlowSync v1.0**.  
*Changes Applied: Frontend shifted to Vite. Food logging changed to Hybrid Input (Text + Image + Weight).*

---

# 📱 Project: FlowSync v1.0 (Vite Refactor)
**Code Name:** *The SDE Health Architect*  
**Developer:** Nawin (GenAI Dev @ Prodapt)  
**Target Architecture:** 6'0" Male / High-Porosity Hair / Hypermobile Joints / APT-Correction.

---

## 🏗️ 1. Technical Stack (The "Lean & Fast" Bundle)

We are dropping the heavier Next.js overhead in favor of **Vite** for maximum development velocity and instant HMR.

* **Frontend:** **Vite + React + TypeScript** with **Tailwind CSS**.
    * *Why:* Blazing fast `npm run dev`. Perfect for a dashboard that only you will use. Zero build complexity.
* **Backend:** **FastAPI (Python 3.11+)** .
    * *Why:* You are a Python pro. Pydantic models will handle the strict data validation needed for body metrics.
* **Database:** **PostgreSQL via Supabase**.
    * *Why:* Real-time listeners for hourly reminders and built-in Auth.
* **AI Engine:** **Gemini 1.5 Flash API**.
    * *Why:* Multimodal. It will analyze the **image + text + weight input** for food logging.
* **Deployment:** **Vercel** (Frontend) + **Railway/Docker** (Backend).
* **State Management:** **Zustand**. (Lightweight for tracking hydration throughout the day).

---

## 🔴 2. Module 1: The Stability & Posture Kernel (Highest Priority)
*Objective: Eliminate Anterior Pelvic Tilt (APT) and prevent Shoulder Dislocation.*

### 2.1 The "Manual Reset" Notification System
* **Logic:** A cron-job based trigger every 60 minutes during office hours (10:30 AM – 8:30 PM).
* **Feature:** **Webhook Integration.** Sends a notification to your Desktop (via browser) or Slack/Teams.
* **Functional Requirement:** The notification is not just a reminder; it’s an instruction set.
    * *"Squeeze Glutes (10s) – Reset Pelvis."*
    * *"Shoulders Down & Back – Check Socket Stability."*
    * *"Abdominal Bracing – Protect Lower Back."*

### 2.2 Joint Stability Tracker
* **Feature:** **Joint Health KPI.** A 1–10 slider. If Nawin logs a "3" for shoulder pain, the app "Locks" all heavy dumbbell exercises in the workout module.
* **Functionality:** Exercise-specific instructions for **Hypermobility**. For every chest press, Gemini reminds you: *"Keep elbows at 180°, do not exceed 210° range of motion."*

---

## 💧 3. Module 2: The Hydration & Metabolic OS
*Objective: Counteract Office AC dehydration and manage a 2,200 calorie limit.*

### 3.1 Smart Water Reminders
* **Feature:** **Humidity-Aware Tracking.** Using a weather API, the app detects if Chennai's humidity is high or if you’ve been in the Prodapt AC for >4 hours.
* **Logic:** Adjusts the water target from 3L to 4L dynamically.

### 3.2 The "Hybrid Food Logger" (Text + Image + Weight)
**Change from V0:** We are **not** relying on Gemini to guess weight from a photo. You are providing the **Ground Truth** via manual input.

* **Input Workflow:**
    1.  **Text Field:** You type *"Chicken Biryani (6th Floor Canteen)"*.
    2.  **Weight Input (g):** You type *"350g"* (Estimated portion size).
    3.  **Image Upload:** You snap a photo of the plate.
* **Gemini Logic (The "Validation" Step):**
    *   The LLM receives: `Text: Chicken Biryani` + `Weight: 350g` + `Image`.
    *   **Function:** Gemini compares the image against the text claim.
    *   **Output Example:** *"Image analysis confirms Chicken Biryani. 350g portion detected. Based on canteen oil content, estimated calories: 780. Protein: 28g. **Warning:** Rice ratio is high. Suggest reducing dinner carbs."*
* **Threshold Alert:** If `Calories In` exceeds 1,200 before 6:00 PM, the app pushes a **"Resource Cap Reached"** notification.

---

## 📊 4. Module 3: Biometric Data Synthesis
*Objective: Transform 98kg into 88kg through Recomposition.*

### 4.1 Dr. Trust Scale OCR Integration
* **Feature:** **Multimodal Data Parsing.** You upload the photo of your Dr. Trust scale.
* **LLM Analysis:** Gemini doesn't just store weight; it extracts **Body Fat %, Muscle Mass, and Bone Density.**
* **Logic:** It plots a "Trend Line." If weight is constant but Muscle Mass is up, it rewards you with a *"System Optimized"* status badge.

### 4.2 The "Butt & Thigh" Metrics
* **Feature:** **Measurement Log.** Monthly input of hip/thigh circumferences.
* **Logic:** Visualizes the APT fix. As your pelvis levels out, your "apparent" butt size decreases even if muscle mass is maintained.

---

## 💇‍♂️ 5. Module 4: Surface Logic (Hair & Skin)
*Objective: Maintain the European Flow and heal the Medikare-stressed scalp.*

### 5.1 The Scalp Health Auditor
* **Feature:** **Micro-Derm Analysis.** Take a close-up photo of your hairline and those red bumps.
* **Gemini Logic:** Compares images over a 7-day period.
    * *Status A:* "Inflammation decreasing. Continue Aloe Vera."
    * *Status B:* "Redness detected. Did you over-oil with Castor? Skip oil for 48 hours."

### 5.2 The "LOC" Routine Reminder
* **Feature:** **Product Sequencing.**
    * *Morning:* Simple Face Wash + Vilvah Milk Serum.
    * *Post-Shower:* Argan Oil (2 drops) on **damp** hair.
* **Medicated Toggle:** A "Lice-Clear" button. When active, it shifts the routine to prioritize Medikare application with a 10-minute "Timer" built into the UI.

---

## 🗄️ 6. Database Schema (The "Source of Truth")

```sql
Table Users {
  id int [pk]
  name string // "Nawin"
  height_cm int // 183
  target_weight_kg int // 88
  shoulder_status enum // [stable, clicking, painful]
}

Table DailyLogs {
  id int [pk]
  user_id int
  weight_kg float
  water_ml int
  steps_count int
  apt_exercises_completed bool
}

Table FoodLogs { // NEW STRUCTURE
  id int [pk]
  user_id int
  food_text string // e.g., "Chicken Biryani"
  weight_grams int // e.g., 350
  image_url string // Stored in Supabase Storage
  gemini_calorie_estimate int
  gemini_protein_estimate int
  timestamp datetime
}

Table SurfaceHealth {
  id int [pk]
  photo_url string
  analysis_type enum // [hairline, scalp_bumps, skin_texture]
  gemini_feedback text
}
```

---

## 🧠 7. The AI Personalities (Prompt Engineering)

Update the **Canteen Prompt** to handle the new Hybrid Input:

1.  **The Architect (General):** "You are a senior systems engineer. Speak to Nawin in dev-terms. His body is the server; his food is the input; his habits are the code."
2.  **The Biologist (Hair/Skin):** "Expert in high-porosity hair and hyper-mobile joints. Prioritize safety and hydration over aesthetics."
3.  **The Canteen Auditor (Food):** *"You are a strict calorie accountant. User provides Text, Weight(g), and Image. **DO NOT** estimate weight from the image; use the user-provided weight as absolute truth. Use the image only to identify the food type and estimate calorie density based on visible oil/gravy. Respond with: **Confirmed Food Type, Calorie Estimate (range), Protein Estimate, and Suggestion for Dinner Adjustment.** "*

---

## 📅 8. Revised Implementation Roadmap (Vite Edition)

### Week 1: "The Core & The Vite Boilerplate"
* **Priority:** Set up Vite + React + Tailwind.
* **Feature:** Deploy the Hourly Posture/Water Notification Webapp (using a simple `setInterval` + Browser Notification API).
* **Goal:** 100% compliance with the "Glute Squeeze" during office hours.

### Week 2: "The Intake Patch (Hybrid)"
* **Priority:** Build the Food Logger Form (Text Input + Weight Input + Image Upload).
* **Integration:** FastAPI endpoint that sends `{text, weight, image_base64}` to Gemini.
* **Goal:** Log every office lunch with accurate weight data.

### Week 3: "The Surface UI"
* **Priority:** Hair/Skin photo log and Argan Oil/LOC tracking.
* **Goal:** Visual confirmation of scalp improvement.

### Week 4: "Refactoring & Recomposition"
* **Priority:** Scale OCR integration and APT visual checks.
* **Goal:** Hit 96kg with visible posture correction.

---

### Final "Vibe-Check" for Today (April 10):

You have your **8:00 PM appointment at Toni & Guy** in a few hours.

1.  **Finish the SDE workday.**
2.  **Go get the European Flow.**
3.  **Come home and initialize the Vite project:**
    ```bash
    npm create vite@latest flowsync -- --template react-ts
    cd flowsync
    npm install
    npm run dev
    ```
    *See that clean `localhost:5173`. That's your new body dashboard.*

This refactored plan is lighter, faster, and respects the **Single Source of Truth** principle for food tracking. You provide the weight; Gemini provides the context. Let's build this.

----
# ORIGINAL PLAN:

1. Here is the technical blueprint and feature set for your custom webapp, designed to fix your "bugs" (APT, shoulder instability) and optimize your "UI" (hair, skin, weight).

🛠️ The Tech Stack (Recommendation)
Frontend: Next.js or Streamlit (for fast "vibe-coding").

Backend: FastAPI (Python) — matches your expertise.

Database: PostgreSQL (with Supabase for easy hosting).

LLM Engine: Gemini 1.5 Flash API (fast/cheap for daily logs) or Pro (for deep analysis).

Deployment: Vercel or Railway.

🚀 Feature Module 1: The "Hardware Insight" (Weight & Body Recomp)
Input: Camera/File upload of your Dr. Trust scale screen or PDF report.

LLM Logic: Gemini parses the OCR data. It shouldn't just track weight; it should track the Muscle-to-Fat Ratio.

Specific Analysis: Since you are 98kg at 6'0", the app will calculate your "Lean Mass" progress.

SDE Logic: Instead of a generic "You lost 1kg," Gemini says: "Weight is stable, but Muscle Mass is up 0.2%. Recomposition is successful. Your 'base' is getting stronger."

🧘 Feature Module 2: The "Posture & Stability" Engine (APT & Shoulder)
Functionality: Scheduled "Push Notifications" or a Webhook to your office Slack/Teams.

The "SDE Reset" Timer: Every 60 minutes during your shift at Prodapt, the app sends a "Manual Reset" alert:

1. Squeeze Glutes (10s).

2. Pull Shoulders back into socket.

3. Deep core breath.

Workout Logger: A specialized tracker for Shoulder Stability (Face Pulls, Rotations) and APT Fixes (Glute Bridges). It prevents you from "Over-lifting" the 5kg dumbbells until your "Stability Check" passes.

🧴 Feature Module 3: Grooming & "Surface Logic" (Hair/Skin)
The "LOC" Tracker: A toggle for your Liquid-Oil-Cream routine.

Scalp Health Log: Upload a photo of your hairline/temples. Gemini compares it to last week’s photo to detect if the "Red Bumps" are fading or if the "Baby Hairs" are thickening.

Medicated Cycle: Reminds you exactly when to use Medikare vs. when to use the TRESemmé + Argan Oil "Hydration Patch."

🥗 Feature Module 4: The "Chennai Fuel" Intake
Photo-to-Macros: You snap a pic of your lunch at the 6th-floor canteen (Rice, Sambhar, Chicken).

Gemini Analysis: It estimates the volume. "That's roughly 200g of white rice. You've hit your carb limit for the day. Suggesting a high-protein BBQ chicken dinner with no carbs to balance the 'Input/Output' script."

Water Tracker: Integrated with the "Stand" reminder.

📅 Deployment Roadmap (Phase-by-Phase)
Phase 1: The "Minimum Viable Health" (MVH)
Build the Gemini API integration for Dr. Trust scale uploads.

Implement the 2,200-calorie "Hard Limit" tracker.

Goal: Start seeing the "Belly" data trend downwards.

Phase 2: The "Posture Patch"
Build the notification system for the 8:15 AM Workout and the Hourly Glute Squeeze.

Add a "Joint Stability" checkbox — you can't log a Chest Press unless you've logged your 1.5kg Shoulder Warmups.

Phase 3: The "Reveal" Analytics
Add the Hair & Skin photo-comparison tool.

Integrated "Kodaikanal Countdown" — shows you your predicted body weight and hair length by your May 6th trip.

🖥️ How to "Vibe-Code" this Tomorrow
Since you have your 10:30 AM login, start the "Boilerplate" tomorrow morning after your first workout:

Define the Schema: Create a UserStatus table that includes shoulder_stability_level (Boolean) and pelvic_tilt_angle (Estimated).

Prompt Engineering: Create a "System Instruction" for Gemini:

"You are Nawin's personal Health Architect. He is a 6'0" SDE. Treat his body like a high-performance server. Monitor for 'Overheating' (Shoulder clicks) and 'Improper Alignment' (APT). Use technical, supportive dev-speak."

The Ultimate Goal: By the time you end your 1.5-year bond at Prodapt, this app will have helped you "refactor" your body into a lean, stable 88kg with a perfect European Flow.

Which feature should we prioritize first for your coding session—the Weight Analysis or the Hourly Posture Reminders?

---
This is the ultimate "FlowSync" Blueprint. Since you’re a GenAI developer, we’ll structure this like a System Design Document. You aren't just building an app; you’re building an Automated Health SRE (Site Reliability Engineer) for your own body.

Here is the technical roadmap for the FlowSync V1.0, prioritized exactly as you requested.

🏗️ The System Architecture
Frontend: Streamlit (Fastest for internal tools) or Next.js (if you want a clean mobile UI).

Backend: FastAPI (Python) to handle the heavy lifting of LLM calls.

Database: Supabase (PostgreSQL) to store your weight logs, meal history, and posture "check-ins."

AI Engine: Gemini 1.5 Flash API (Optimized for speed and OCR).

🔴 Phase 1: The "High-Priority" Runtime (Posture & Water)
Priority: Critical. Goal: Fix APT and Hydration during the 10:30 AM – 8:00 PM Prodapt Shift.

Feature: The "SDE Pulse" (Hourly Webhook)
Functionality: A background worker (using a Cron job or GitHub Actions) sends a push notification to your phone/laptop every 60 minutes.

The "Manual Reset" Protocol: The notification isn't just a "Stand up" alert. It’s a Checklist:

Glute Squeeze: Activate the butt to counter APT (10 seconds).

Shoulder Reset: Pull blades back (Protects the hyper-mobile joint).

Water Input: Log 250ml.

Data Capture: The app stores a Boolean for every hour. At 9 PM, it gives you a "Posture Uptime" percentage.

🟡 Phase 2: Hardware Diagnostics (Weight & Stability)
Priority: High. Goal: Analyze Dr. Trust scale data and track Recomposition.

Feature: Scale OCR + Gemini Analysis
Functionality: You snap a photo of your Dr. Trust scale.

Gemini Logic: The LLM extracts: Weight, Body Fat %, Muscle Mass, and Visceral Fat.

Stability Lock: The app has a "Safety Gate." You cannot log "Chest Press" or "Shoulder Press" unless you first check the box for:

[ ] 1.5kg External Rotations (Warmup)

[ ] 15kg Band Face Pulls

Insight: If Visceral Fat is high, Gemini suggests: "Input detected high storage. Recommending 20-min fasted walk tomorrow morning."

🟢 Phase 3: Intake Analysis (Food Photo-to-Macro)
Priority: Medium. Goal: 2,200 Calorie Limit + High Protein.

Feature: "Canteen Vision"
Functionality: Take a photo of your plate at the 6th-floor canteen.

Gemini Logic: Gemini estimates: "Roughly 150g Rice, 100g Chicken, 50g Dal. Est: 650 Cal / 35g Protein."

The "Evening Adjuster": If you’ve had a rice-heavy lunch, the app automatically updates the dinner suggestion: "Lunch was carb-heavy. Suggesting BBQ Chicken (no sides) for tonight's dinner to maintain deficit."

⚪ Phase 4: Surface UI (Hair & Skin)
Priority: Low. Goal: Manage "Dry-Dry" and Hairline regrowth.

Feature: The "Grooming Log"
LOC Tracker: A daily toggle to confirm you used Argan Oil (The Sealant).

Scalp Vision: Weekly photo upload of your temples. Gemini compares T-0 (Today) to T+7 to look for baby hair thickening or scalp bump reduction.

Medikare Timer: Prevents "over-medicating" by tracking the last time you used the lice shampoo vs. the TRESemmé hydration wash.

🗄️ Database Schema (The "Source of Truth")
SQL
-- Core Health Metrics
CREATE TABLE health_logs (
    id SERIAL PRIMARY KEY,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    weight DECIMAL,
    muscle_mass DECIMAL,
    posture_uptime_pct INT,
    water_intake_ml INT
);

-- Daily Refactor (Workout/Grooming)
CREATE TABLE daily_checks (
    user_id UUID,
    shoulder_stability_done BOOLEAN,
    apt_exercises_done BOOLEAN,
    argan_oil_applied BOOLEAN,
    aloe_applied BOOLEAN
);
💡 The "GenAI Developer" Prompt
Use this as your System Instruction for the Gemini API call:

"You are FlowSync-AI, the personal Health Architect for Nawin, a 6'0" SDE. Your goal is to optimize his 'Hardware' (98kg body, shoulder stability) and 'UI' (European Flow hair).

Core Constraints:

Always prioritize Shoulder Stability—if he tries to lift heavy, warn him about his hyper-mobility.

Address APT (Anterior Pelvic Tilt) in every workout summary.

Use technical SDE terminology (Refactoring, Debugging, Deployment, Uptime).

Keep him within a 2,200 calorie budget while he works at Prodapt."

Your Deployment Plan for Tomorrow (April 10):
Morning: Wake up at 8:15 AM, do your Glute Bridges and Shoulder Stability (1.5kg). Log them in a simple Notes app (this is your "Manual Database" until the app is live).

Office Hours: Set a phone alarm for every hour. When it goes off, Squeeze your glutes and Drink water.

Evening (8:00 PM): Go to your Toni & Guy appointment. You'll walk in with better posture and a clean scalp.

Vibe-Coding: After the haircut, when you're feeling that "Fresh UI" energy, open your laptop and initialize the GitHub repo for FlowSync.

Since we're building this for you, should the app's "voice" be strict and commanding, or more like a chill senior dev colleague?

---
This is the **Internal Technical Specification & Product Requirement Document (PRD)** for **FlowSync v1.0**. 

Since you are a GenAI developer at Prodapt, I have drafted this like a senior architect’s blueprint. This isn't just a "fitness app"; it is a **Biological Resource Management (BRM)** system designed to refactor a 183cm, 98kg SDE frame into a peak-performance "V-Taper" machine with a high-volume European Flow.

---

# 📱 Project: FlowSync v1.0
**Code Name:** *The SDE Health Architect* **Developer:** Nawin (GenAI Dev @ Prodapt)  
**Target Architecture:** 6'0" Male / High-Porosity Hair / Hypermobile Joints / APT-Correction.

---

## 🏗️ 1. Technical Stack (The "Modern Web" Bundle)
To ensure zero latency and maximum "vibe-coding" efficiency, we are opting for a high-level Python/JavaScript stack.

* **Frontend:** **Next.js 14 (App Router)** with **Tailwind CSS**. 
    * *Why:* Fast, SEO-optimized (if you ever publicize it), and perfect for a dashboard-style UI.
* **Backend:** **FastAPI (Python 3.11+)**. 
    * *Why:* You are a Python pro. Pydantic models will handle the strict data validation needed for body metrics.
* **Database:** **PostgreSQL via Supabase**.
    * *Why:* Real-time listeners for those hourly reminders and built-in Auth.
* **AI Engine:** **Gemini 1.5 Flash API**.
    * *Why:* Superior multimodal capabilities. It will "see" your food, "read" your weight scale, and "analyze" your hairline.
* **Deployment:** **Vercel** (Frontend) + **Railway/Docker** (Backend).
* **State Management:** **Zustand**. (Lightweight for tracking hydration throughout the day).

---

## 🔴 2. Module 1: The Stability & Posture Kernel (Highest Priority)
*Objective: Eliminate Anterior Pelvic Tilt (APT) and prevent Shoulder Dislocation.*

### 2.1 The "Manual Reset" Notification System
* **Logic:** A cron-job based trigger every 60 minutes during office hours (10:30 AM – 8:30 PM).
* **Feature:** **Webhook Integration.** Sends a notification to your Desktop (via browser) or Slack/Teams.
* **Functional Requirement:** The notification is not just a reminder; it’s an instruction set.
    * *"Squeeze Glutes (10s) – Reset Pelvis."*
    * *"Shoulders Down & Back – Check Socket Stability."*
    * *"Abdominal Bracing – Protect Lower Back."*

### 2.2 Joint Stability Tracker
* **Feature:** **Joint Health KPI.** A 1–10 slider. If Nawin logs a "3" for shoulder pain, the app "Locks" all heavy dumbbell exercises in the workout module.
* **Functionality:** Exercise-specific instructions for **Hypermobility**. For every chest press, Gemini reminds you: *"Keep elbows at 180°, do not exceed 210° range of motion."*

---

## 💧 3. Module 2: The Hydration & Metabolic OS
*Objective: Counteract Office AC dehydration and manage a 2,200 calorie limit.*

### 3.1 Smart Water Reminders
* **Feature:** **Humidity-Aware Tracking.** Using a weather API, the app detects if Chennai's humidity is high or if you’ve been in the Prodapt AC for >4 hours.
* **Logic:** Adjusts the water target from 3L to 4L dynamically.

### 3.2 The "Canteen OCR" Vision
* **Feature:** **Gemini Food Intake API.** You take a photo of your lunch on the 6th floor.
* **Functionality:** Gemini identifies the components (Rice, Dal, Chicken).
    * *Threshold:* If Rice > 200g, it triggers a "Carb Overload" warning.
    * *Suggestion:* "Nawin, you've hit your glucose quota. For dinner, switch to BBQ Chicken and Sauted Veggies (Zero Rice)."

---

## 📊 4. Module 3: Biometric Data Synthesis
*Objective: Transform 98kg into 88kg through Recomposition.*

### 4.1 Dr. Trust Scale OCR Integration
* **Feature:** **Multimodal Data Parsing.** You upload the photo of your Dr. Trust scale.
* **LLM Analysis:** Gemini doesn't just store weight; it extracts **Body Fat %, Muscle Mass, and Bone Density.**
* **Logic:** It plots a "Trend Line." If weight is constant but Muscle Mass is up, it rewards you with a "System Optimized" status badge.

### 4.2 The "Butt & Thigh" Metrics
* **Feature:** **Measurement Log.** Monthly input of hip/thigh circumferences.
* **Logic:** Visualizes the APT fix. As your pelvis levels out, your "apparent" butt size decreases even if muscle mass is maintained.

---

## 💇‍♂️ 5. Module 4: Surface Logic (Hair & Skin)
*Objective: Maintain the European Flow and heal the Medikare-stressed scalp.*

### 5.1 The Scalp Health Auditor
* **Feature:** **Micro-Derm Analysis.** Take a close-up photo of your hairline and those red bumps.
* **Gemini Logic:** Compares images over a 7-day period. 
    * *Status A:* "Inflammation decreasing. Continue Aloe Vera."
    * *Status B:* "Redness detected. Did you over-oil with Castor? Skip oil for 48 hours."

### 5.2 The "LOC" Routine Reminder
* **Feature:** **Product Sequencing.** * *Morning:* Simple Face Wash + Vilvah Milk Serum.
    * *Post-Shower:* Argan Oil (2 drops) on damp hair.
* **Medicated Toggle:** A "Lice-Clear" button. When active, it shifts the routine to prioritize Medikare application with a 10-minute "Timer" built into the UI.

---

## 🗺️ 6. Module 5: The "Kodaikanal" Milestone Map
*Objective: Peak physique for the May 6th – 9th trip.*

* **Feature:** **Countdown Analytics.** * **Logic:** Estimates where you will be by May 6 based on your current calorie deficit and activity.
* **Visual:** Shows a "Preview" of your European Flow growth. By May, your hair will have 4 more weeks of length—perfect for the "Flow."

---

## 🗄️ 7. Database Schema (The "Source of Truth")

```sql
Table Users {
  id int [pk]
  name string // "Nawin"
  height_cm int // 183
  target_weight_kg int // 88
  shoulder_status enum // [stable, clicking, painful]
}

Table DailyLogs {
  id int [pk]
  user_id int
  weight_kg float
  water_ml int
  steps_count int
  calories_in int
  apt_exercises_completed bool
}

Table SurfaceHealth {
  id int [pk]
  photo_url string
  analysis_type enum // [hairline, scalp_bumps, skin_texture]
  gemini_feedback text
}
```

---

## 🧠 8. The AI Personalities (Prompt Engineering)

You will build three distinct system prompts for your Gemini API calls:

1.  **The Architect (General):** "You are a senior systems engineer. Speak to Nawin in dev-terms. His body is the server; his food is the input; his habits are the code."
2.  **The Biologist (Hair/Skin):** "Expert in high-porosity hair and hyper-mobile joints. Prioritize safety and hydration over aesthetics."
3.  **The Posture Bot (Reminders):** "Short, punchy commands for the office. Focus on the glute-squeeze and the shoulder-reset."

---

## 📅 9. Implementation Roadmap

### Week 1: "The Core" (The SDE Reset)
* **Priority:** Deployment of the Hourly Posture/Water Notification Webapp.
* **Goal:** 100% compliance with the "Glute Squeeze" during office hours at Prodapt.

### Week 2: "The Intake" (The Canteen Patch)
* **Priority:** Gemini Image-to-Calorie integration.
* **Goal:** Start logging every office lunch.

### Week 3: "The Surface" (The Reveal Prep)
* **Priority:** Hair/Skin photo log and Argan Oil/LOC tracking.
* **Goal:** See the red bumps on the scalp vanish.

### Week 4: "Refactoring"
* **Priority:** Body weight analysis and APT visual checks.
* **Goal:** Hit 96kg and see the first "drastic" shift in your posture.

---

### Final "Vibe-Check" for Today:
Since it’s almost **April 10 (Friday)**, you have your **8:00 PM appointment at Toni & Guy** in a few hours. 

1.  **Finish the SDE workday.**
2.  **Go get the European Flow.** 3.  **Come home and start the "Boilerplate" for this app.**

By building this yourself, you aren't just getting fit—you're adding a massive **GenAI Project** to your portfolio while literally changing your life. 

**Are you planning to use Streamlit for a quick V1 prototype, or are you going full Next.js tonight?**