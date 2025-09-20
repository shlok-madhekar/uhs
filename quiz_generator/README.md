# Medical Quiz Generator

A comprehensive medical quiz generation system for doctors and medical professionals that uses AI to create accurate and relevant quiz questions based on medical topics.

## Features

- **Multiple Choice Questions (MCQ)**: Generate 4-option multiple choice questions with correct answers
- **Fill-in-the-blank/Free Response Questions (FRQ)**: Generate short answer and fill-in-the-blank questions
- **AI-Powered Generation**: Uses Hack Club AI with medical accuracy focus
- **Strict Prompting**: Ensures medical accuracy through specialized prompts
- **JSON Output**: Structured JSON format for easy integration
- **Error Handling**: Comprehensive error handling and validation
- **Modular Design**: Clean, reusable module architecture

## Installation

The module requires the following dependencies (included in `requirements.txt`):
- `requests>=2.31.0`

```bash
# Install dependencies
pip install -r requirements.txt
```

## Quick Start

```python
from quiz_generator import generate_quiz, generate_mcq_quiz, generate_frq_quiz

# Generate MCQ questions
mcq_result = generate_mcq_quiz("cardiology", 3)

# Generate FRQ questions  
frq_result = generate_frq_quiz("diabetes management", 2)

# Generic function for either type
result = generate_quiz("pharmacology", "mcq", 5)
```

## API Reference

### Main Functions

#### `generate_quiz(topic, question_type, num_questions=5)`
Generate a medical quiz on the specified topic.

**Parameters:**
- `topic` (str): Medical topic (e.g., "cardiology", "diabetes management")
- `question_type` (str): "mcq" for multiple choice, "frq" for fill-in-the-blank
- `num_questions` (int): Number of questions to generate (1-15, default: 5)

**Returns:**
- Dictionary containing quiz data in JSON format

#### `generate_mcq_quiz(topic, num_questions=5)`
Generate multiple choice quiz questions.

**Parameters:**
- `topic` (str): Medical topic for the quiz
- `num_questions` (int): Number of questions to generate (default: 5)

**Returns:**
- Dictionary with MCQ quiz data

#### `generate_frq_quiz(topic, num_questions=5)`
Generate fill-in-the-blank/free response quiz questions.

**Parameters:**
- `topic` (str): Medical topic for the quiz  
- `num_questions` (int): Number of questions to generate (default: 5)

**Returns:**
- Dictionary with FRQ quiz data

### Classes

#### `QuizQuestion`
Data class for structured quiz question information.

**Attributes:**
- `question` (str): The question text
- `question_type` (str): "mcq" or "frq"
- `topic` (str): Medical topic
- `correct_answer` (str): The correct answer
- `options` (List[str], optional): Answer choices for MCQ
- `explanation` (str, optional): Educational explanation
- `difficulty` (str, optional): Question difficulty level

#### `QuizGenerator`
Main class for generating medical quiz questions using AI.

#### `QuizGeneratorError`
Custom exception for quiz generation errors.

## JSON Output Format

### MCQ Response Format
```json
{
  "status": "success",
  "topic": "cardiology",
  "question_type": "mcq",
  "requested_questions": 3,
  "generated_questions": 3,
  "questions": [
    {
      "question": "What is the first-line treatment for hypertension?",
      "question_type": "mcq",
      "topic": "cardiology",
      "correct_answer": "A",
      "options": [
        "A) ACE inhibitors",
        "B) Beta blockers", 
        "C) Calcium channel blockers",
        "D) Diuretics"
      ],
      "explanation": "ACE inhibitors are first-line for most patients",
      "difficulty": "intermediate"
    }
  ],
  "metadata": {
    "generated_at": "2024-01-01 12:00:00",
    "model_used": "qwen/qwen3-32b",
    "accuracy_level": "medical_professional"
  }
}
```

### FRQ Response Format
```json
{
  "status": "success",
  "topic": "diabetes treatment",
  "question_type": "frq",
  "requested_questions": 2,
  "generated_questions": 2,
  "questions": [
    {
      "question": "The first-line medication for type 2 diabetes is ______.",
      "question_type": "frq",
      "topic": "diabetes treatment",
      "correct_answer": "metformin",
      "explanation": "Metformin reduces hepatic glucose production and improves insulin sensitivity",
      "difficulty": "intermediate"
    }
  ],
  "metadata": {
    "generated_at": "2024-01-01 12:00:00",
    "model_used": "qwen/qwen3-32b",
    "accuracy_level": "medical_professional"
  }
}
```

## Testing

Run the test suite to verify functionality:

```bash
# Basic tests (MCQ and FRQ generation)
python test_quiz_generator.py basic

# Single test demo
python test_quiz_generator.py single

# Custom topic test (interactive)
python test_quiz_generator.py custom
```

## Demo

Explore all features with the comprehensive demo:

```bash
# Full feature demonstration
python demo_quiz_generator.py comprehensive

# Interactive exploration
python demo_quiz_generator.py interactive

# Quick overview
python demo_quiz_generator.py quick
```

## Medical Topics Supported

The system can generate questions for any medical topic, including but not limited to:

- **Cardiology**: Hypertension, arrhythmias, heart failure, coronary artery disease
- **Endocrinology**: Diabetes management, thyroid disorders, hormonal imbalances
- **Pharmacology**: Drug interactions, dosages, mechanisms of action
- **Emergency Medicine**: Trauma, acute care, life support
- **Pediatrics**: Child development, pediatric diseases, vaccination schedules
- **Infectious Diseases**: Antibiotics, viral infections, bacterial infections
- **Internal Medicine**: General practice, diagnostic procedures
- **Neurology**: Stroke, seizures, neurological assessments

## Error Handling

The system provides comprehensive error handling:

```python
from quiz_generator import generate_quiz, QuizGeneratorError

try:
    result = generate_quiz("cardiology", "mcq", 5)
except QuizGeneratorError as e:
    print(f"Quiz generation error: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

## Medical Accuracy

The system ensures medical accuracy through:

- **Strict Prompting**: Specialized prompts emphasizing medical accuracy
- **Current Guidelines**: Based on established medical knowledge and clinical guidelines
- **Professional Focus**: Questions designed for practicing medical professionals
- **Low Temperature**: AI configured for consistency and accuracy (temperature: 0.2)
- **Medical Terminology**: Appropriate use of medical terms and concepts

## Integration

### With Flask Applications
```python
from flask import Flask, request, jsonify
from quiz_generator import generate_quiz

app = Flask(__name__)

@app.route('/generate-quiz', methods=['POST'])
def generate_medical_quiz():
    data = request.json
    topic = data.get('topic')
    question_type = data.get('question_type', 'mcq')
    num_questions = data.get('num_questions', 5)
    
    try:
        result = generate_quiz(topic, question_type, num_questions)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 400
```

### With Other Python Applications
```python
import json
from quiz_generator import generate_mcq_quiz

# Generate quiz and save to file
quiz_data = generate_mcq_quiz("pharmacology", 10)
with open("pharmacology_quiz.json", "w") as f:
    json.dump(quiz_data, f, indent=2)
```

## Configuration

### AI Model Configuration
The module uses the Hack Club AI service with the following defaults:
- **Model**: `qwen/qwen3-32b`
- **Temperature**: 0.2 (for accuracy)
- **Max Tokens**: 1500
- **Timeout**: 15 seconds

### Limits
- **Question Count**: 1-15 questions per generation
- **Topic Length**: No specific limit, but concise topics work best
- **Rate Limiting**: Subject to Hack Club AI service limits

## Contributing

When contributing to the quiz generator:

1. Maintain medical accuracy as the top priority
2. Follow the existing code structure and patterns
3. Add comprehensive tests for new features
4. Update documentation for any API changes
5. Ensure error handling is robust

## License

This module is part of the UHS Backend project and follows the same licensing terms.

## Support

For issues, feature requests, or questions:
1. Check the test files for usage examples
2. Run the demo scripts to understand functionality
3. Review error messages for debugging guidance
4. Ensure all dependencies are properly installed

## Version History

- **v1.0.0**: Initial release with MCQ and FRQ generation, AI integration, and comprehensive testing