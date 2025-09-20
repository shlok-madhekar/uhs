"""
AI Consultation Module

This module provides AI-powered patient simulation capabilities for medical education.
It includes interactive virtual patients that can respond to doctor inquiries,
maintain consistent medical histories, and provide realistic consultation experiences.

Features:
- Interactive AI patient simulation
- Realistic patient personas with medical conditions
- Chat-based consultation interface
- Empathy and diagnostic accuracy scoring
- Session management and tracking

Author: AI Consultation System
Version: 1.0.0
"""

from .patient_simulation import (
    AIPatientSimulator,
    PatientPersona,
    ConsultationSession,
    ConsultationMessage,
    PatientState,
    PatientSimulationError,
    create_patient_simulation,
    start_consultation,
    demo_consultation
)

__all__ = [
    'AIPatientSimulator',
    'PatientPersona',
    'ConsultationSession',
    'ConsultationMessage',
    'PatientState',
    'PatientSimulationError',
    'create_patient_simulation',
    'start_consultation',
    'demo_consultation'
]

__version__ = "1.0.0"
__author__ = "AI Consultation System"
