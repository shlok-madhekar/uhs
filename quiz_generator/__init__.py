"""
Quiz Generator Module

A comprehensive medical quiz generation system for doctors that uses AI to create
accurate and relevant quiz questions based on medical topics.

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

from .quiz_generator import (
    QuizQuestion,
    QuizGenerator,
    QuizGeneratorError,
    generate_quiz,
    generate_mcq_quiz,
    generate_frq_quiz
)

__version__ = "1.0.0"
__author__ = "Quiz Generator System"

__all__ = [
    "QuizQuestion",
    "QuizGenerator",
    "QuizGeneratorError",
    "generate_quiz",
    "generate_mcq_quiz",
    "generate_frq_quiz"
]
