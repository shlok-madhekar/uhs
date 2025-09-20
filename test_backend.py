#!/usr/bin/env python3
"""
Backend Testing Script for UHS Medical Education Platform

This script tests all the backend modules to ensure they're working correctly
before integrating with the frontend APIs.

Modules tested:
- Quiz Generator
- Medicine Search
- AI Patient Simulation

Usage: python test_backend.py
"""

import sys
import os
import json
import traceback
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_quiz_generator():
    """Test the quiz generator module"""
    print("=" * 60)
    print("TESTING QUIZ GENERATOR MODULE")
    print("=" * 60)

    try:
        from quiz_generator.quiz_generator import generate_quiz, QuizGenerator

        print("✓ Successfully imported quiz generator module")

        # Test basic quiz generation
        print("\n1. Testing basic MCQ generation...")
        quiz_data = generate_quiz(
            topic="cardiology",
            num_questions=1,
            question_type="mcq",
            difficulty="moderate"
        )

        if quiz_data and isinstance(quiz_data, dict) and 'questions' in quiz_data:
            question = quiz_data['questions'][0]
            print(f"✓ Generated quiz successfully")
            print(f"   Question: {question.get('question', 'N/A')[:80]}...")
            print(f"   Type: {question.get('question_type', 'N/A')}")
            print(f"   Options: {len(question.get('options', []))} options")
        else:
            print("✗ Quiz generation returned unexpected format")
            print(f"   Result: {quiz_data}")

        # Test quiz generator class directly
        print("\n2. Testing QuizGenerator class...")
        generator = QuizGenerator(demo_mode=True)
        print("✓ QuizGenerator instance created")

        # Test demo questions
        demo_questions = generator._generate_demo_questions("general medicine", 1, "mcq")
        if demo_questions:
            print("✓ Demo questions generated successfully")
            print(f"   Number of questions: {len(demo_questions)}")
        else:
            print("✗ Demo questions generation failed")

    except Exception as e:
        print(f"✗ Quiz generator test failed: {str(e)}")
        print(f"   Error details: {traceback.format_exc()}")

    print("\n" + "=" * 60)

def test_medicine_search():
    """Test the medicine search module"""
    print("TESTING MEDICINE SEARCH MODULE")
    print("=" * 60)

    try:
        from medicine_appendix.medicine_search import search_by_symptom, MedicineSearch

        print("✓ Successfully imported medicine search module")

        # Test symptom-based search
        print("\n1. Testing symptom-based medicine search...")
        results = search_by_symptom("headache")

        if results and isinstance(results, list):
            print(f"✓ Search returned {len(results)} results")
            if len(results) > 0:
                first_result = results[0]
                print(f"   First result: {first_result.get('name', 'N/A')}")
                print(f"   Indication: {first_result.get('indication', 'N/A')[:50]}...")
        else:
            print("✗ Search returned unexpected format or no results")
            print(f"   Result: {results}")

        # Test MedicineSearch class
        print("\n2. Testing MedicineSearch class...")
        searcher = MedicineSearch()
        print("✓ MedicineSearch instance created")

        # Test direct medicine search
        search_results = searcher.search_medicine("ibuprofen")
        if search_results:
            print("✓ Direct medicine search successful")
            print(f"   Number of results: {len(search_results) if isinstance(search_results, list) else 1}")
        else:
            print("! Direct medicine search returned no results (may be expected)")

    except Exception as e:
        print(f"✗ Medicine search test failed: {str(e)}")
        print(f"   Error details: {traceback.format_exc()}")

    print("\n" + "=" * 60)

def test_patient_simulation():
    """Test the AI patient simulation module"""
    print("TESTING AI PATIENT SIMULATION MODULE")
    print("=" * 60)

    try:
        from ai_consultation.patient_simulation import (
            AIPatientSimulator,
            start_consultation,
            create_patient_simulation
        )

        print("✓ Successfully imported patient simulation module")

        # Test patient simulator creation
        print("\n1. Testing patient simulator creation...")
        simulator = create_patient_simulation()
        print("✓ Patient simulator created successfully")
        print(f"   Demo patients available: {len(simulator.demo_patients)}")

        # Test consultation session
        print("\n2. Testing consultation session...")
        session_id = simulator.create_consultation_session()
        print(f"✓ Consultation session created: {session_id}")

        # Test patient introduction
        print("\n3. Testing patient introduction...")
        intro = simulator.get_patient_introduction(session_id)
        if intro and isinstance(intro, dict):
            print("✓ Patient introduction generated")
            print(f"   Patient: {intro.get('patient_name', 'N/A')}")
            print(f"   Introduction: {intro.get('introduction', 'N/A')[:80]}...")
        else:
            print("✗ Patient introduction failed")

        # Test doctor message
        print("\n4. Testing doctor-patient interaction...")
        response = simulator.send_doctor_message(
            session_id,
            "Can you tell me more about your symptoms?",
            "question"
        )

        if response and isinstance(response, dict):
            print("✓ Patient response generated")
            print(f"   Response: {response.get('patient_response', 'N/A')[:80]}...")
            print(f"   Empathy score: {response.get('empathy_score', 'N/A')}")
            print(f"   Diagnostic accuracy: {response.get('diagnostic_accuracy', 'N/A')}")
        else:
            print("✗ Patient response generation failed")

        # Test session summary
        print("\n5. Testing session summary...")
        summary = simulator.get_session_summary(session_id)
        if summary:
            print("✓ Session summary generated")
            print(f"   Duration: {summary.get('duration_minutes', 'N/A')} minutes")
            print(f"   Messages: {summary.get('total_messages', 'N/A')}")

        # Clean up
        simulator.end_consultation(session_id)
        print("✓ Session ended successfully")

    except Exception as e:
        print(f"✗ Patient simulation test failed: {str(e)}")
        print(f"   Error details: {traceback.format_exc()}")

    print("\n" + "=" * 60)

def test_ai_connectivity():
    """Test AI service connectivity"""
    print("TESTING AI SERVICE CONNECTIVITY")
    print("=" * 60)

    try:
        import requests

        # Test Hack Club AI endpoint
        print("\n1. Testing Hack Club AI connectivity...")

        ai_url = "https://ai.hackclub.com/chat/completions"
        test_payload = {
            "model": "qwen/qwen3-32b",
            "messages": [
                {
                    "role": "system",
                    "content": "You are a helpful assistant."
                },
                {
                    "role": "user",
                    "content": "Say 'Hello from UHS Backend Test' and nothing else."
                }
            ],
            "max_tokens": 50,
            "temperature": 0.1
        }

        response = requests.post(ai_url, json=test_payload, timeout=10)

        if response.status_code == 200:
            data = response.json()
            ai_response = data.get('choices', [{}])[0].get('message', {}).get('content', '')
            print("✓ AI service connectivity successful")
            print(f"   Response: {ai_response.strip()}")
        else:
            print(f"✗ AI service returned status code: {response.status_code}")
            print(f"   Response: {response.text[:200]}...")

    except requests.exceptions.RequestException as e:
        print(f"✗ AI connectivity test failed: {str(e)}")
    except Exception as e:
        print(f"✗ AI connectivity test error: {str(e)}")

    print("\n" + "=" * 60)

def check_dependencies():
    """Check if all required dependencies are installed"""
    print("CHECKING DEPENDENCIES")
    print("=" * 60)

    required_packages = [
        'requests',
        'json',
        'time',
        'random',
        'typing',
        'dataclasses',
        'enum',
        'datetime'
    ]

    missing_packages = []

    for package in required_packages:
        try:
            __import__(package)
            print(f"✓ {package}")
        except ImportError:
            print(f"✗ {package} - MISSING")
            missing_packages.append(package)

    if missing_packages:
        print(f"\nMissing packages: {', '.join(missing_packages)}")
        print("Please install missing packages using: pip install <package_name>")
        return False
    else:
        print("\n✓ All dependencies are available")
        return True

    print("\n" + "=" * 60)

def main():
    """Main test runner"""
    print("🏥 UHS BACKEND TESTING SUITE")
    print("=" * 60)
    print("Testing all backend modules for functionality...")
    print()

    # Check dependencies first
    if not check_dependencies():
        print("❌ Dependency check failed. Please install missing packages.")
        return

    # Run all tests
    try:
        test_quiz_generator()
        test_medicine_search()
        test_patient_simulation()
        test_ai_connectivity()

        print("🎉 TESTING COMPLETE")
        print("=" * 60)
        print("All backend modules have been tested.")
        print("Check the output above for any errors or issues.")
        print()
        print("Next steps:")
        print("1. Fix any failing tests")
        print("2. Start the Next.js frontend: cd v0-lucra-website-design-main && npm run dev")
        print("3. Test the API endpoints at http://localhost:3000")

    except KeyboardInterrupt:
        print("\n\n⏹️  Testing interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Unexpected error during testing: {str(e)}")
        print(traceback.format_exc())

if __name__ == "__main__":
    main()
