# UHS Backend - Medical Training Platform

A comprehensive backend system for medical training, featuring AI-powered consultation simulations, quiz generation, and medicine reference tools.

## Features

### 🩺 AI Consultation
- **Patient Simulation**: Interactive AI-powered patient scenarios for medical training
- **Clinical Decision Support**: Practice diagnostic and treatment decisions in a safe environment
- **Real-time Feedback**: Get immediate feedback on medical consultations

### 📚 Quiz Generator
- **Dynamic Quiz Creation**: Generate medical quizzes for various specialties
- **Adaptive Learning**: Personalized quiz difficulty based on performance
- **Comprehensive Question Bank**: Wide range of medical topics and scenarios

### 💊 Medicine Appendix
- **Drug Reference**: Comprehensive medicine search and information system
- **Interaction Checker**: Check for drug interactions and contraindications
- **Dosage Guidelines**: Access to proper dosing information

### 🌐 Website Integration
- **Modern UI**: Clean and intuitive user interface
- **Responsive Design**: Works seamlessly across all devices
- **User Management**: Secure authentication and user profiles

## Project Structure

```
uhs-backend/
├── ai_consultation/          # AI-powered patient consultation system
│   ├── __init__.py
│   └── patient_simulation.py
├── medicine_appendix/        # Medicine reference and search
│   ├── __init__.py
│   └── medicine_search.py
├── quiz_generator/          # Quiz generation and management
├── v0-lucra-website-design-main/  # Frontend website design
├── requirements.txt         # Python dependencies
├── test_backend.py         # Backend testing suite
└── HACKATHON_GUIDE.md      # Development guidelines
```

## Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd uhs-backend
   ```

2. **Create a virtual environment**
   ```bash
   python3 -m venv medicine_env
   source medicine_env/bin/activate  # On Windows: medicine_env\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Running the Backend
```bash
python test_backend.py
```

### AI Consultation Module
```python
from ai_consultation.patient_simulation import PatientSimulator

# Initialize patient simulation
simulator = PatientSimulator()
# Start consultation session
```

### Medicine Search
```python
from medicine_appendix.medicine_search import MedicineSearchEngine

# Search for medications
search_engine = MedicineSearchEngine()
results = search_engine.search("aspirin")
```

## API Endpoints

- `POST /consultation/start` - Start a new AI consultation session
- `GET /medicine/search` - Search medicine database
- `POST /quiz/generate` - Generate a new quiz
- `GET /quiz/results` - Get quiz results and analytics

## Development

### Testing
```bash
python test_backend.py
```

### Contributing
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a pull request

## Technologies Used

- **Python** - Backend development
- **Flask/FastAPI** - Web framework
- **AI/ML Libraries** - For patient simulation
- **SQLite/PostgreSQL** - Database
- **HTML/CSS/JavaScript** - Frontend

## License

This project is developed for medical education purposes.

## Support

For questions or support, please refer to the `HACKATHON_GUIDE.md` file or contact the development team.

---

**Note**: This is a medical training platform intended for educational purposes only. Not for actual patient care or clinical decision making.