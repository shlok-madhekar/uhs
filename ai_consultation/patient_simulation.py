"""
AI Patient Simulation Module

An interactive AI-powered patient simulation system for medical education.
This module creates realistic virtual patients that medical students and doctors
can interview, examine, and diagnose for training purposes.

Features:
- Interactive chat-based patient consultations
- AI-generated patient personas with consistent medical histories
- Realistic symptom presentations and responses
- Medical history tracking and consistency
- Empathy and diagnostic accuracy scoring
- Integration with Hack Club AI for natural conversations

Author: AI Consultation System
Version: 1.0.0
"""

import requests
import json
import time
import random
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class PatientState(Enum):
    """Enum for patient consultation states"""
    INITIAL = "initial"
    HISTORY_TAKING = "history_taking"
    PHYSICAL_EXAM = "physical_exam"
    DIAGNOSIS = "diagnosis"
    TREATMENT = "treatment"
    COMPLETED = "completed"


@dataclass
class PatientPersona:
    """Data class for patient persona information"""
    name: str
    age: int
    gender: str
    chief_complaint: str
    medical_history: str
    current_symptoms: str
    physical_findings: str
    correct_diagnosis: str
    severity: str = "moderate"
    personality_traits: List[str] = field(default_factory=list)
    anxiety_level: str = "moderate"


@dataclass
class ConsultationMessage:
    """Data class for consultation message"""
    timestamp: datetime
    sender: str  # "doctor" or "patient"
    message: str
    message_type: str = "text"  # "text", "examination", "question"
    empathy_score: Optional[float] = None


@dataclass
class ConsultationSession:
    """Data class for tracking consultation session"""
    session_id: str
    patient: PatientPersona
    state: PatientState
    messages: List[ConsultationMessage] = field(default_factory=list)
    empathy_score: float = 0.0
    diagnostic_accuracy: float = 0.0
    consultation_quality: float = 0.0
    start_time: datetime = field(default_factory=datetime.now)


class PatientSimulationError(Exception):
    """Custom exception for patient simulation errors"""
    pass


class AIPatientSimulator:
    """
    AI-powered patient simulation for medical education

    This class creates interactive virtual patients that respond realistically
    to doctor inquiries, maintaining consistency with their medical condition
    and personality throughout the consultation.
    """

    def __init__(self):
        self.ai_base_url = "https://ai.hackclub.com/chat/completions"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Medical-Patient-Simulator/1.0.0',
            'Content-Type': 'application/json'
        })

        # Pre-defined patient personas for quick demos
        self.demo_patients = self._initialize_demo_patients()

        # Active consultation sessions
        self.active_sessions: Dict[str, ConsultationSession] = {}

    def _initialize_demo_patients(self) -> List[PatientPersona]:
        """Initialize demo patient personas"""
        return [
            PatientPersona(
                name="Sarah Chen",
                age=28,
                gender="female",
                chief_complaint="Severe headaches for the past week",
                medical_history="No significant past medical history. Takes oral contraceptives.",
                current_symptoms="Severe throbbing headache, worse in the morning, nausea, light sensitivity",
                physical_findings="Blood pressure 160/95, fundoscopy shows papilledema, neck stiffness",
                correct_diagnosis="Idiopathic Intracranial Hypertension",
                personality_traits=["anxious", "articulate", "cooperative"],
                anxiety_level="high"
            ),
            PatientPersona(
                name="Robert Martinez",
                age=45,
                gender="male",
                chief_complaint="Chest pain and shortness of breath",
                medical_history="Hypertension, type 2 diabetes, smoking history (20 pack-years)",
                current_symptoms="Crushing chest pain radiating to left arm, sweating, nausea",
                physical_findings="Diaphoretic, heart rate 110, blood pressure 90/60, S3 gallop",
                correct_diagnosis="ST-Elevation Myocardial Infarction",
                personality_traits=["stoic", "worried", "minimizes symptoms"],
                anxiety_level="moderate"
            ),
            PatientPersona(
                name="Emily Thompson",
                age=22,
                gender="female",
                chief_complaint="Abdominal pain",
                medical_history="No significant medical history. Sexually active.",
                current_symptoms="Right lower quadrant pain, nausea, low-grade fever",
                physical_findings="McBurney's point tenderness, positive Rovsing's sign, leukocytosis",
                correct_diagnosis="Acute Appendicitis",
                personality_traits=["young", "scared", "talkative"],
                anxiety_level="high"
            )
        ]

    def _make_ai_request(self, prompt: str, max_tokens: int = 300) -> str:
        """Make request to Hack Club AI service for patient responses"""
        try:
            payload = {
                "model": "qwen/qwen3-32b",
                "messages": [
                    {
                        "role": "system",
                        "content": "You are an AI simulating a realistic patient for medical education. Stay in character, be consistent with the patient's medical condition and personality, and respond naturally to doctor's questions."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "max_tokens": max_tokens,
                "temperature": 0.7
            }

            response = self.session.post(self.ai_base_url, json=payload, timeout=30)
            response.raise_for_status()

            data = response.json()
            return data['choices'][0]['message']['content'].strip()

        except requests.exceptions.RequestException as e:
            raise PatientSimulationError(f"AI request failed: {str(e)}")
        except (KeyError, IndexError) as e:
            raise PatientSimulationError(f"Invalid AI response format: {str(e)}")

    def create_consultation_session(self, patient_name: Optional[str] = None) -> str:
        """Create a new consultation session with a patient"""
        # Generate unique session ID
        session_id = f"session_{int(time.time())}_{random.randint(1000, 9999)}"

        # Select patient (random demo patient if none specified)
        if patient_name:
            patient = next((p for p in self.demo_patients if p.name.lower() == patient_name.lower()), None)
            if not patient:
                raise PatientSimulationError(f"Patient '{patient_name}' not found")
        else:
            patient = random.choice(self.demo_patients)

        # Create session
        session = ConsultationSession(
            session_id=session_id,
            patient=patient,
            state=PatientState.INITIAL
        )

        self.active_sessions[session_id] = session
        return session_id

    def get_patient_introduction(self, session_id: str) -> Dict[str, Any]:
        """Get initial patient introduction"""
        if session_id not in self.active_sessions:
            raise PatientSimulationError("Session not found")

        session = self.active_sessions[session_id]
        patient = session.patient

        introduction = f"Hello doctor, I'm {patient.name}. I'm {patient.age} years old. {patient.chief_complaint}."

        # Add initial message to session
        message = ConsultationMessage(
            timestamp=datetime.now(),
            sender="patient",
            message=introduction,
            message_type="text"
        )
        session.messages.append(message)
        session.state = PatientState.HISTORY_TAKING

        return {
            "session_id": session_id,
            "patient_name": patient.name,
            "patient_age": patient.age,
            "patient_gender": patient.gender,
            "introduction": introduction,
            "state": session.state.value
        }

    def send_doctor_message(self, session_id: str, message: str, message_type: str = "question") -> Dict[str, Any]:
        """Send doctor's message and get patient response"""
        if session_id not in self.active_sessions:
            raise PatientSimulationError("Session not found")

        session = self.active_sessions[session_id]
        patient = session.patient

        # Record doctor's message
        doctor_message = ConsultationMessage(
            timestamp=datetime.now(),
            sender="doctor",
            message=message,
            message_type=message_type
        )
        session.messages.append(doctor_message)

        # Generate patient response based on context
        response = self._generate_patient_response(session, message, message_type)

        # Record patient's response
        patient_message = ConsultationMessage(
            timestamp=datetime.now(),
            sender="patient",
            message=response,
            message_type="text"
        )
        session.messages.append(patient_message)

        # Calculate empathy score for doctor's message
        empathy_score = self._calculate_empathy_score(message, message_type)
        doctor_message.empathy_score = empathy_score

        # Update session scores
        self._update_session_scores(session)

        return {
            "patient_response": response,
            "empathy_score": round(session.empathy_score, 1),
            "diagnostic_accuracy": round(session.diagnostic_accuracy, 1),
            "state": session.state.value,
            "session_id": session_id
        }

    def _generate_patient_response(self, session: ConsultationSession, doctor_message: str, message_type: str) -> str:
        """Generate realistic patient response using AI"""
        patient = session.patient

        # Build context for AI
        context = f"""
        Patient Profile:
        - Name: {patient.name}
        - Age: {patient.age}
        - Gender: {patient.gender}
        - Chief Complaint: {patient.chief_complaint}
        - Medical History: {patient.medical_history}
        - Current Symptoms: {patient.current_symptoms}
        - Personality: {', '.join(patient.personality_traits)}
        - Anxiety Level: {patient.anxiety_level}

        Current State: {session.state.value}

        Previous conversation context:
        {self._get_conversation_context(session)}

        Doctor's {message_type}: "{doctor_message}"

        Respond as the patient would, staying in character. Be realistic about what a patient would know/remember.
        If asked about physical examination findings, remind the doctor they need to examine you.
        Keep responses conversational and human-like.
        """

        try:
            response = self._make_ai_request(context)
            return response
        except PatientSimulationError:
            # Fallback response if AI fails
            return self._get_fallback_response(doctor_message, message_type, patient)

    def _get_conversation_context(self, session: ConsultationSession) -> str:
        """Get recent conversation context for AI"""
        recent_messages = session.messages[-6:]  # Last 6 messages
        context = ""
        for msg in recent_messages:
            context += f"{msg.sender}: {msg.message}\n"
        return context

    def _get_fallback_response(self, doctor_message: str, message_type: str, patient: PatientPersona) -> str:
        """Provide fallback response if AI fails"""
        fallback_responses = {
            "question": f"I'm not sure how to answer that. Could you ask me something else about my {patient.chief_complaint.lower()}?",
            "examination": "Please go ahead with the examination, doctor.",
            "text": "I understand, doctor. What would you like to know?"
        }
        return fallback_responses.get(message_type, "Could you repeat that, doctor?")

    def _calculate_empathy_score(self, message: str, message_type: str) -> float:
        """Calculate empathy score for doctor's message"""
        empathy_keywords = [
            "understand", "feel", "sorry", "concern", "worry", "comfort",
            "reassure", "support", "help", "care", "listen"
        ]

        message_lower = message.lower()
        score = 0.0

        # Base score for different message types
        if message_type == "question":
            score = 70.0
        elif message_type == "examination":
            score = 75.0
        else:
            score = 65.0

        # Bonus for empathy keywords
        for keyword in empathy_keywords:
            if keyword in message_lower:
                score += 5.0

        # Penalty for harsh or clinical language
        harsh_words = ["just", "simply", "obviously", "clearly"]
        for word in harsh_words:
            if word in message_lower:
                score -= 5.0

        return min(100.0, max(0.0, score))

    def _update_session_scores(self, session: ConsultationSession):
        """Update overall session scores"""
        # Calculate average empathy score
        empathy_scores = [msg.empathy_score for msg in session.messages if msg.empathy_score is not None]
        if empathy_scores:
            session.empathy_score = sum(empathy_scores) / len(empathy_scores)

        # Simple diagnostic accuracy based on relevant questions asked
        relevant_questions = len([msg for msg in session.messages if msg.sender == "doctor" and any(
            keyword in msg.message.lower() for keyword in ["pain", "symptom", "history", "medication", "exam"]
        )])
        session.diagnostic_accuracy = min(100.0, relevant_questions * 15.0)

    def perform_physical_examination(self, session_id: str, examination_type: str) -> Dict[str, Any]:
        """Perform physical examination on patient"""
        if session_id not in self.active_sessions:
            raise PatientSimulationError("Session not found")

        session = self.active_sessions[session_id]
        patient = session.patient

        # Update state
        session.state = PatientState.PHYSICAL_EXAM

        # Get relevant physical findings
        findings = self._get_examination_findings(patient, examination_type)

        # Record examination
        exam_message = ConsultationMessage(
            timestamp=datetime.now(),
            sender="doctor",
            message=f"Performing {examination_type}",
            message_type="examination"
        )
        session.messages.append(exam_message)

        return {
            "examination_type": examination_type,
            "findings": findings,
            "session_id": session_id,
            "state": session.state.value
        }

    def _get_examination_findings(self, patient: PatientPersona, examination_type: str) -> str:
        """Get physical examination findings for patient"""
        # This would typically be more sophisticated, but for demo purposes:
        if "head" in examination_type.lower() or "neuro" in examination_type.lower():
            if "headache" in patient.chief_complaint.lower():
                return patient.physical_findings
        elif "cardiac" in examination_type.lower() or "heart" in examination_type.lower():
            if "chest" in patient.chief_complaint.lower():
                return patient.physical_findings
        elif "abdom" in examination_type.lower():
            if "abdom" in patient.chief_complaint.lower():
                return patient.physical_findings

        return "Normal examination findings."

    def get_session_summary(self, session_id: str) -> Dict[str, Any]:
        """Get consultation session summary"""
        if session_id not in self.active_sessions:
            raise PatientSimulationError("Session not found")

        session = self.active_sessions[session_id]
        patient = session.patient

        return {
            "session_id": session_id,
            "patient_name": patient.name,
            "correct_diagnosis": patient.correct_diagnosis,
            "empathy_score": round(session.empathy_score, 1),
            "diagnostic_accuracy": round(session.diagnostic_accuracy, 1),
            "total_messages": len(session.messages),
            "duration_minutes": round((datetime.now() - session.start_time).total_seconds() / 60, 1),
            "state": session.state.value
        }

    def end_consultation(self, session_id: str) -> Dict[str, Any]:
        """End consultation session"""
        if session_id not in self.active_sessions:
            raise PatientSimulationError("Session not found")

        session = self.active_sessions[session_id]
        session.state = PatientState.COMPLETED

        summary = self.get_session_summary(session_id)

        # Clean up session (optional - you might want to keep for review)
        # del self.active_sessions[session_id]

        return summary


# Convenience functions for easy integration
def create_patient_simulation() -> AIPatientSimulator:
    """Create a new patient simulation instance"""
    return AIPatientSimulator()


def start_consultation(patient_name: Optional[str] = None) -> tuple[AIPatientSimulator, str]:
    """Start a new consultation session"""
    simulator = create_patient_simulation()
    session_id = simulator.create_consultation_session(patient_name)
    return simulator, session_id


def demo_consultation():
    """Demo function to test patient simulation"""
    try:
        simulator, session_id = start_consultation()

        # Get patient introduction
        intro = simulator.get_patient_introduction(session_id)
        print(f"Patient: {intro['introduction']}")

        # Simulate doctor questions
        questions = [
            "Can you tell me more about your symptoms?",
            "When did this start?",
            "How would you rate your pain on a scale of 1-10?"
        ]

        for question in questions:
            response = simulator.send_doctor_message(session_id, question)
            print(f"Doctor: {question}")
            print(f"Patient: {response['patient_response']}")
            print(f"Empathy Score: {response['empathy_score']}")
            print()

        # Get session summary
        summary = simulator.get_session_summary(session_id)
        print("Session Summary:", summary)

    except Exception as e:
        print(f"Demo error: {e}")


if __name__ == "__main__":
    demo_consultation()
