from __future__ import annotations

import base64
import json
from dataclasses import dataclass
from typing import Any

import httpx

from ..config import settings


@dataclass
class FoodInsight:
    calories_estimate: float
    protein_estimate: float
    confidence: str
    summary: str
    provider: str


@dataclass
class CoachBrief:
    summary: str
    provider: str


class HealthAIService:
    def analyze_food(
        self,
        meal_name: str,
        weight_grams: int,
        notes: str | None = None,
        image_bytes: bytes | None = None,
        image_mime_type: str | None = None,
    ) -> FoodInsight:
        payload = {
            "meal_name": meal_name,
            "weight_grams": weight_grams,
            "notes": notes or "",
        }

        if settings.gemini_api_key:
            try:
                response = self._call_gemini_food(payload, image_bytes, image_mime_type)
                return FoodInsight(provider="gemini", **response)
            except Exception:
                pass

        if settings.groq_api_key:
            try:
                response = self._call_groq_food(payload)
                return FoodInsight(provider="groq", **response)
            except Exception:
                pass

        return self._heuristic_food(meal_name, weight_grams, notes)

    def generate_coach_brief(self, context: dict[str, Any]) -> CoachBrief:
        if settings.gemini_api_key:
            try:
                return CoachBrief(
                    summary=self._call_gemini_brief(context),
                    provider="gemini",
                )
            except Exception:
                pass

        if settings.groq_api_key:
            try:
                return CoachBrief(
                    summary=self._call_groq_brief(context),
                    provider="groq",
                )
            except Exception:
                pass

        return CoachBrief(
            summary=self._heuristic_brief(context),
            provider="heuristic",
        )

    def provider_status(self) -> dict[str, str]:
        return {
            "gemini": "configured" if settings.gemini_api_key else "not_configured",
            "groq": "configured" if settings.groq_api_key else "not_configured",
            "fallback": "heuristic_ready",
        }

    def _call_gemini_food(
        self,
        payload: dict[str, Any],
        image_bytes: bytes | None,
        image_mime_type: str | None,
    ) -> dict[str, Any]:
        parts: list[dict[str, Any]] = [
            {
                "text": (
                    "You are FlowSync's meal analyst. "
                    "Use the user-provided weight as truth. "
                    "Estimate calories and protein, then return JSON with keys "
                    "calories_estimate, protein_estimate, confidence, summary. "
                    f"Meal payload: {json.dumps(payload)}"
                )
            }
        ]
        if image_bytes:
            parts.append(
                {
                    "inline_data": {
                        "mime_type": image_mime_type or "image/jpeg",
                        "data": base64.b64encode(image_bytes).decode("utf-8"),
                    }
                }
            )

        response = httpx.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{settings.gemini_model}:generateContent",
            params={"key": settings.gemini_api_key},
            json={
                "contents": [{"role": "user", "parts": parts}],
                "generationConfig": {"temperature": 0.2},
            },
            timeout=20.0,
        )
        response.raise_for_status()
        data = response.json()
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        return self._extract_json(text)

    def _call_groq_food(self, payload: dict[str, Any]) -> dict[str, Any]:
        response = httpx.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {settings.groq_api_key}"},
            json={
                "model": settings.groq_model,
                "temperature": 0.2,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are FlowSync's meal analyst. Return only JSON with keys "
                            "calories_estimate, protein_estimate, confidence, summary."
                        ),
                    },
                    {"role": "user", "content": json.dumps(payload)},
                ],
            },
            timeout=20.0,
        )
        response.raise_for_status()
        data = response.json()
        text = data["choices"][0]["message"]["content"]
        return self._extract_json(text)

    def _call_gemini_brief(self, context: dict[str, Any]) -> str:
        response = httpx.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{settings.gemini_model}:generateContent",
            params={"key": settings.gemini_api_key},
            json={
                "contents": [
                    {
                        "role": "user",
                        "parts": [
                            {
                                "text": (
                                    "You are FlowSync's daily health ops coach. "
                                    "Write a concise supportive brief based only on the provided context. "
                                    "Avoid medical claims. Mention wins, drift, and one next step. "
                                    f"Context: {json.dumps(context)}"
                                )
                            }
                        ],
                    }
                ],
                "generationConfig": {"temperature": 0.4},
            },
            timeout=20.0,
        )
        response.raise_for_status()
        data = response.json()
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()

    def _call_groq_brief(self, context: dict[str, Any]) -> str:
        response = httpx.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {settings.groq_api_key}"},
            json={
                "model": settings.groq_model,
                "temperature": 0.4,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are FlowSync's supportive daily coach. "
                            "Avoid medical claims and keep the brief practical."
                        ),
                    },
                    {"role": "user", "content": json.dumps(context)},
                ],
            },
            timeout=20.0,
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()

    def _extract_json(self, raw_text: str) -> dict[str, Any]:
        text = raw_text.strip()
        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end == -1:
            raise ValueError("No JSON object found in model response")
        parsed = json.loads(text[start : end + 1])
        return {
            "calories_estimate": float(parsed["calories_estimate"]),
            "protein_estimate": float(parsed["protein_estimate"]),
            "confidence": str(parsed.get("confidence", "medium")),
            "summary": str(parsed["summary"]),
        }

    def _heuristic_food(self, meal_name: str, weight_grams: int, notes: str | None) -> FoodInsight:
        meal = meal_name.lower()
        lookup = [
            ("biryani", 180, 7.5),
            ("rice", 130, 2.7),
            ("dal", 116, 6.5),
            ("chicken", 190, 27),
            ("paneer", 265, 18),
            ("egg", 155, 13),
            ("oats", 389, 16),
            ("salad", 60, 2.5),
            ("curd", 98, 3.5),
        ]

        calories_per_100g = 150
        protein_per_100g = 6.0
        confidence = "low"
        for keyword, calories, protein in lookup:
            if keyword in meal:
                calories_per_100g = calories
                protein_per_100g = protein
                confidence = "medium"
                break

        calories_estimate = round((weight_grams / 100.0) * calories_per_100g, 1)
        protein_estimate = round((weight_grams / 100.0) * protein_per_100g, 1)
        dinner_hint = "Keep dinner lighter on carbs if this was a rice-heavy meal." if "rice" in meal or "biryani" in meal else "Anchor the next meal around hydration and protein."
        note_fragment = f" Notes: {notes}." if notes else ""
        summary = (
            f"Local estimate for {meal_name} at {weight_grams}g: about {calories_estimate} kcal "
            f"and {protein_estimate}g protein.{note_fragment} {dinner_hint}"
        )
        return FoodInsight(
            calories_estimate=calories_estimate,
            protein_estimate=protein_estimate,
            confidence=confidence,
            summary=summary,
            provider="heuristic",
        )

    def _heuristic_brief(self, context: dict[str, Any]) -> str:
        today = context["today"]
        food_logs = context.get("recent_food_logs", [])
        latest_biometrics = context.get("latest_biometrics")
        memory_hits = context.get("memory_hits", [])

        wins: list[str] = []
        drifts: list[str] = []

        if today["posture_resets"] >= 3:
            wins.append("posture resets are showing up consistently")
        else:
            drifts.append("posture consistency is still low today")

        if today["water_consumed_ml"] >= today["water_target_ml"] * 0.6:
            wins.append("hydration is moving in the right direction")
        else:
            drifts.append("water intake is behind target")

        if today["calories_consumed"] <= today["calorie_budget"]:
            wins.append("calorie budget is still under control")
        else:
            drifts.append("calorie intake has moved above the current budget")

        if latest_biometrics and latest_biometrics.get("weight_kg"):
            wins.append(f"latest weight log is captured at {latest_biometrics['weight_kg']} kg")

        if not food_logs:
            drifts.append("no meals have been logged yet, so nutrition visibility is thin")

        next_step = "Log the next reset with water and pain level, then keep dinner protein-forward."
        if today["average_pain_level"] is not None and today["average_pain_level"] >= 6:
            next_step = "Pain is elevated, so keep training conservative and prioritize recovery work."

        parts: list[str] = []
        if wins:
            parts.append("Wins: " + "; ".join(wins[:3]) + ".")
        if drifts:
            parts.append("Watch-outs: " + "; ".join(drifts[:3]) + ".")
        parts.append("Next step: " + next_step)
        if memory_hits:
            parts.append("Memory note: " + memory_hits[0])
        return " ".join(parts)
