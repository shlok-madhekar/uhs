"""
Quiz Generator Module

A comprehensive medical quiz generation system for doctors that creates
accurate and relevant quiz questions based on medical topics using AI.

Features:
- Generate Multiple Choice Questions (MCQ) with 4 options
- Generate Fill-in-the-blank/Free Response Questions (FRQ)
- AI-powered question generation using Hack Club AI
- Strict prompting for medical accuracy
- JSON output format for easy integration
- Error handling and validation

Author: Quiz Generator System
Version: 1.0.0
"""

import requests
import json
import re
import time
import random
from typing import Dict, List, Optional, Union
from dataclasses import dataclass
from enum import Enum


class QuestionType(Enum):
    """Enum for quiz question types"""
    MCQ = "mcq"
    FRQ = "frq"


@dataclass
class QuizQuestion:
    """Data class for structured quiz question information"""
    question: str
    question_type: str  # "mcq" or "frq"
    topic: str
    correct_answer: str
    options: Optional[List[str]] = None  # Only for MCQ
    explanation: Optional[str] = None
    difficulty: Optional[str] = None

    def to_dict(self) -> Dict:
        """Convert question to dictionary format"""
        result = {
            "question": self.question,
            "question_type": self.question_type,
            "topic": self.topic,
            "correct_answer": self.correct_answer
        }

        if self.options:
            result["options"] = self.options
        if self.explanation:
            result["explanation"] = self.explanation
        if self.difficulty:
            result["difficulty"] = self.difficulty

        return result


class QuizGeneratorError(Exception):
    """Custom exception for quiz generation errors"""
    pass


class QuizGenerator:
    """
    Medical Quiz Generator using AI

    This class generates medical quiz questions for doctors based on specified
    topics using the Hack Club AI service with strict prompting for accuracy.
    """

    def __init__(self, demo_mode: bool = False):
        self.ai_base_url = "https://ai.hackclub.com/chat/completions"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Medical-Quiz-Generator/1.0.0'
        })
        self.demo_mode = demo_mode

        # Fallback models in case primary fails
        self.fallback_models = [
            "qwen/qwen3-32b",
            "meta-llama/llama-3.1-8b-instruct",
            "gpt-3.5-turbo"
        ]

    def _make_ai_request(self, prompt: str, model: str = "qwen/qwen3-32b", max_retries: int = 3) -> str:
        """
        Make request to Hack Club AI service with medical accuracy focus and retry logic

        Args:
            prompt: The prompt to send to AI
            model: AI model to use (default is most capable for medical content)
            max_retries: Maximum number of retry attempts

        Returns:
            AI response text
        """
        # Try primary model first, then fallbacks
        models_to_try = [model] + [m for m in self.fallback_models if m != model]

        for model_attempt, current_model in enumerate(models_to_try):
            for attempt in range(max_retries + 1):
                try:
                    payload = {
                        "model": current_model,
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": 1500,
                        "temperature": 0.2  # Low temperature for accuracy
                    }

                    response = self.session.post(
                        self.ai_base_url,
                        json=payload,
                        headers={"Content-Type": "application/json"},
                        timeout=15
                    )
                    response.raise_for_status()

                    result = response.json()
                    if model_attempt > 0:
                        print(f"✅ Successfully used fallback model: {current_model}")
                    return result['choices'][0]['message']['content'].strip()

                except requests.exceptions.HTTPError as e:
                    if e.response.status_code == 429 and attempt < max_retries:
                        # Rate limit hit, wait with exponential backoff
                        wait_time = (2 ** attempt) + random.uniform(0, 1)
                        print(f"⏳ Rate limit hit with {current_model}, waiting {wait_time:.1f} seconds...")
                        time.sleep(wait_time)
                        continue
                    elif e.response.status_code == 429 and model_attempt < len(models_to_try) - 1:
                        # Rate limit on this model, try next model
                        print(f"⚠️  Model {current_model} rate limited, trying fallback...")
                        break
                    else:
                        print(f"❌ HTTP Error with {current_model}: {e}")
                        if model_attempt < len(models_to_try) - 1:
                            break  # Try next model
                        else:
                            raise QuizGeneratorError(f"All models failed: {e}")
                except Exception as e:
                    if attempt < max_retries:
                        # Other errors, brief wait and retry
                        wait_time = 1 + random.uniform(0, 0.5)
                        print(f"⏳ Request failed with {current_model}, retrying in {wait_time:.1f} seconds...")
                        time.sleep(wait_time)
                        continue
                    elif model_attempt < len(models_to_try) - 1:
                        print(f"⚠️  Model {current_model} failed, trying fallback...")
                        break  # Try next model
                    else:
                        raise QuizGeneratorError(f"All models failed after retries: {e}")

        raise QuizGeneratorError(f"All available models failed after {max_retries} retries each")

    def _generate_demo_questions(self, topic: str, question_type: str, num_questions: int) -> List[QuizQuestion]:
        """Generate demo questions when API is unavailable"""
        demo_questions = []

        if question_type == "mcq":
            mcq_templates = [
                {
                    "question": f"What is the first-line treatment for {topic}?",
                    "options": ["A) ACE inhibitors", "B) Beta blockers", "C) Calcium channel blockers", "D) Diuretics"],
                    "correct_answer": "A",
                    "explanation": f"This is a demo question about {topic} treatment options."
                },
                {
                    "question": f"Which diagnostic test is most specific for {topic}?",
                    "options": ["A) ECG", "B) Blood test", "C) X-ray", "D) MRI"],
                    "correct_answer": "A",
                    "explanation": f"This is a demo question about {topic} diagnosis."
                },
                {
                    "question": f"What is the most common complication of {topic}?",
                    "options": ["A) Heart failure", "B) Stroke", "C) Kidney disease", "D) Vision loss"],
                    "correct_answer": "A",
                    "explanation": f"This is a demo question about {topic} complications."
                }
            ]

            for i in range(min(num_questions, len(mcq_templates))):
                template = mcq_templates[i]
                question = QuizQuestion(
                    question=template["question"],
                    question_type="mcq",
                    topic=topic,
                    correct_answer=template["correct_answer"],
                    options=template["options"],
                    explanation=template["explanation"],
                    difficulty="demo"
                )
                demo_questions.append(question)

        else:  # FRQ
            frq_templates = [
                {
                    "question": f"The primary medication for {topic} is ______.",
                    "correct_answer": "demo medication",
                    "explanation": f"This is a demo question about {topic} treatment."
                },
                {
                    "question": f"The gold standard test for {topic} is ______.",
                    "correct_answer": "demo test",
                    "explanation": f"This is a demo question about {topic} diagnosis."
                },
                {
                    "question": f"The most serious complication of {topic} is ______.",
                    "correct_answer": "demo complication",
                    "explanation": f"This is a demo question about {topic} complications."
                }
            ]

            for i in range(min(num_questions, len(frq_templates))):
                template = frq_templates[i]
                question = QuizQuestion(
                    question=template["question"],
                    question_type="frq",
                    topic=topic,
                    correct_answer=template["correct_answer"],
                    explanation=template["explanation"],
                    difficulty="demo"
                )
                demo_questions.append(question)

        return demo_questions

    def _create_mcq_prompt(self, topic: str, num_questions: int) -> str:
        """Create a strict prompt for MCQ generation"""
        return f"""Generate {num_questions} multiple choice medical questions about {topic}. Do not use <think> tags. Respond immediately with valid JSON only.

{{
  "questions": [
    {{
      "question": "What is the first-line treatment for hypertension?",
      "options": [
        "A) ACE inhibitors",
        "B) Beta blockers",
        "C) Calcium channel blockers",
        "D) Diuretics"
      ],
      "correct_answer": "A",
      "explanation": "ACE inhibitors are first-line for most patients",
      "difficulty": "intermediate"
    }}
  ]
}}

Generate {num_questions} questions about {topic}. Medical accuracy required. JSON format only:"""

    def _create_frq_prompt(self, topic: str, num_questions: int) -> str:
        """Create a strict prompt for FRQ generation"""
        return f"""Generate {num_questions} fill-in-the-blank medical questions about {topic}. Do not use <think> tags. Respond immediately with valid JSON only.

{{
  "questions": [
    {{
      "question": "The first-line treatment for hypertension is ______.",
      "correct_answer": "ACE inhibitors",
      "explanation": "ACE inhibitors are recommended as first-line therapy",
      "difficulty": "intermediate"
    }}
  ]
}}

Generate {num_questions} questions about {topic}. Medical accuracy required. JSON format only:"""

    def _parse_ai_response(self, response: str, question_type: str, topic: str) -> List[QuizQuestion]:
        """
        Parse AI response and convert to QuizQuestion objects

        Args:
            response: Raw AI response
            question_type: "mcq" or "frq"
            topic: Medical topic

        Returns:
            List of QuizQuestion objects
        """
        try:
            # Handle thinking tags and extract JSON
            cleaned_response = response.strip()

            # If response contains <think> tags, extract content after them
            if "<think>" in cleaned_response:
                # Find the end of thinking and start of actual response
                think_end = cleaned_response.find("</think>")
                if think_end != -1:
                    cleaned_response = cleaned_response[think_end + 8:].strip()
                else:
                    # If no closing tag, try to find JSON pattern
                    json_start = cleaned_response.find('{')
                    if json_start != -1:
                        cleaned_response = cleaned_response[json_start:]

            # Remove markdown formatting
            if cleaned_response.startswith("```json"):
                cleaned_response = cleaned_response[7:]
            if cleaned_response.startswith("```"):
                cleaned_response = cleaned_response[3:]
            if cleaned_response.endswith("```"):
                cleaned_response = cleaned_response[:-3]

            # Extract JSON if embedded in text
            json_start = cleaned_response.find('{')
            json_end = cleaned_response.rfind('}')
            if json_start != -1 and json_end != -1 and json_end > json_start:
                cleaned_response = cleaned_response[json_start:json_end + 1]

            # Parse JSON
            data = json.loads(cleaned_response)

            if "questions" not in data:
                raise QuizGeneratorError("Invalid response format: missing 'questions' key")

            questions = []
            for q_data in data["questions"]:
                # Validate required fields
                if "question" not in q_data or "correct_answer" not in q_data:
                    continue

                # Create QuizQuestion object
                question = QuizQuestion(
                    question=q_data["question"],
                    question_type=question_type,
                    topic=topic,
                    correct_answer=q_data["correct_answer"],
                    options=q_data.get("options") if question_type == "mcq" else None,
                    explanation=q_data.get("explanation"),
                    difficulty=q_data.get("difficulty", "intermediate")
                )
                questions.append(question)

            return questions

        except json.JSONDecodeError as e:
            raise QuizGeneratorError(f"Failed to parse AI response as JSON: {e}")
        except Exception as e:
            raise QuizGeneratorError(f"Error parsing AI response: {e}")

    def generate_quiz(self, topic: str, question_type: str, num_questions: int = 5) -> Dict:
        """
        Generate a medical quiz on the specified topic

        Args:
            topic: Medical topic (e.g., "cardiology", "diabetes management")
            question_type: "mcq" or "frq"
            num_questions: Number of questions to generate (default: 5)

        Returns:
            Dictionary containing quiz data in JSON format
        """
        # Validate inputs
        if not topic or not topic.strip():
            raise QuizGeneratorError("Topic cannot be empty")

        if question_type.lower() not in ["mcq", "frq"]:
            raise QuizGeneratorError("Question type must be 'mcq' or 'frq'")

        if num_questions < 1 or num_questions > 15:
            raise QuizGeneratorError("Number of questions must be between 1 and 15")

        question_type = question_type.lower()

        try:
            # Check if demo mode is enabled
            if self.demo_mode:
                print("🎭 Demo mode: Using sample questions (API unavailable)")
                questions = self._generate_demo_questions(topic, question_type, num_questions)
            else:
                # Create appropriate prompt
                if question_type == "mcq":
                    prompt = self._create_mcq_prompt(topic, num_questions)
                else:
                    prompt = self._create_frq_prompt(topic, num_questions)

                # Make AI request
                ai_response = self._make_ai_request(prompt)

                # Parse response
                questions = self._parse_ai_response(ai_response, question_type, topic)

            if not questions:
                raise QuizGeneratorError("No valid questions generated")

            # Format final response
            result = {
                "status": "success",
                "topic": topic,
                "question_type": question_type,
                "requested_questions": num_questions,
                "generated_questions": len(questions),
                "questions": [q.to_dict() for q in questions],
                "metadata": {
                    "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "model_used": "demo_mode" if self.demo_mode else "qwen/qwen3-32b",
                    "accuracy_level": "demo" if self.demo_mode else "medical_professional"
                }
            }

            return result

        except QuizGeneratorError as e:
            # If AI fails, try demo mode as fallback
            if not self.demo_mode and "failed after" in str(e):
                print("🎭 AI unavailable, falling back to demo mode...")
                self.demo_mode = True
                return self.generate_quiz(topic, question_type, num_questions)
            raise
        except Exception as e:
            raise QuizGeneratorError(f"Unexpected error during quiz generation: {e}")


# Convenience functions for external use
def generate_quiz(topic: str, question_type: str, num_questions: int = 5, demo_mode: bool = False) -> Dict:
    """
    Generate a medical quiz - main interface function

    Args:
        topic: Medical topic for the quiz
        question_type: "mcq" for multiple choice, "frq" for fill-in-the-blank
        num_questions: Number of questions to generate
        demo_mode: Use demo questions when API is unavailable

    Returns:
        Dictionary with quiz data in JSON format
    """
    generator = QuizGenerator(demo_mode=demo_mode)
    return generator.generate_quiz(topic, question_type, num_questions)


def generate_mcq_quiz(topic: str, num_questions: int = 5, demo_mode: bool = False) -> Dict:
    """
    Generate multiple choice quiz questions

    Args:
        topic: Medical topic for the quiz
        num_questions: Number of questions to generate
        demo_mode: Use demo questions when API is unavailable

    Returns:
        Dictionary with MCQ quiz data
    """
    return generate_quiz(topic, "mcq", num_questions, demo_mode)


def generate_frq_quiz(topic: str, num_questions: int = 5, demo_mode: bool = False) -> Dict:
    """
    Generate fill-in-the-blank/free response quiz questions

    Args:
        topic: Medical topic for the quiz
        num_questions: Number of questions to generate
        demo_mode: Use demo questions when API is unavailable

    Returns:
        Dictionary with FRQ quiz data
    """
    return generate_quiz(topic, "frq", num_questions, demo_mode)


def demo_quiz_generation():
    """Demo function to test quiz generation"""
    print("🎯 Medical Quiz Generator Demo")
    print("=" * 40)

    try:
        # Test MCQ generation
        print("\n📝 Generating MCQ Quiz on Hypertension...")
        mcq_result = generate_mcq_quiz("hypertension management", 3)
        print(f"✅ Generated {mcq_result['generated_questions']} MCQ questions")

        # Test FRQ generation
        print("\n📝 Generating FRQ Quiz on Diabetes...")
        frq_result = generate_frq_quiz("diabetes treatment", 2)
        print(f"✅ Generated {frq_result['generated_questions']} FRQ questions")

        print("\n✅ Demo completed successfully!")
        return True

    except Exception as e:
        print(f"❌ Demo failed: {e}")
        return False
