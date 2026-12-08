# AI Interviewer

A full-stack AI mock-interview app. Upload your resume (PDF or text) and a job description, then answer role-specific interview questions one at a time. Each answer is scored by AI with feedback, and you get a final report at the end.

## Screenshots

| Login | Upload Resume & Job Description |
|-------|--------------------------------|
| ![Login](screenshots/login.png) | ![Upload](screenshots/upload.png) |

| Interview Question | Final Report |
|--------------------|--------------|
| ![Question](screenshots/question.png) | ![Report](screenshots/report.png) |

## Features
- Upload a resume (PDF or text) and a job description
- Role-specific questions generated one at a time
- Each answer scored from 1 to 5 with feedback (Gemini AI API)
- Final interview report generated at the end
- Secure JWT authentication with bcrypt password hashing
- Per-user data isolation
- Daily usage limit per user
- Safeguards against prompt injection
- Automated tests with pytest

## Tech Stack
- **Backend:** Python, FastAPI, SQLAlchemy
- **Database:** SQLite
- **Frontend:** HTML, CSS, JavaScript
- **AI:** Gemini AI API
- **Testing:** pytest

## Installation
1. Clone the repo
   ```bash
   git clone https://github.com/kirubalini-g/ai-interviewer.git
   cd ai-interviewer
   ```
2. Create a virtual environment and install dependencies
   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Create a `.env` file (copy from `.env.example`) and add your own keys
   ```
   GEMINI_API_KEY=your_api_key_here
   SECRET_KEY=your_jwt_secret
   ```
4. Run the app
   ```bash
   uvicorn app.main:app --reload
   ```
5. Open `http://127.0.0.1:8000`

## Running Tests
```bash
pytest
```

## Author
**Kirubalini G**
GitHub: [kirubalini-g](https://github.com/kirubalini-g) | Email: kirubalinig784@gmail.com