# AI Interview Assistant 🤖

An AI-powered interview preparation application built using Python, Streamlit, Gemini API and MongoDB. It helps users practice technical interviews through personalized question generation and automated answer evaluation.

## 🚀 Features

- **Topic-Based Practice:** Generate technical interview questions based on selected topics and difficulty levels.
- **Resume-Based Practice:** Upload a PDF resume to extract technical skills and generate personalized questions.
- **AI Answer Evaluation:** Evaluate answers using Gemini and receive scores, strengths and improvement suggestions.
- **Dashboard:** Track interview performance and evaluation statistics.
- **Session History:** Store and review previous interview sessions.
- **Structured Responses:** Use Pydantic to validate AI-generated responses.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | User interface |
| Google Gemini API | Question generation and answer evaluation |
| MongoDB | Session and evaluation storage |
| PyMongo | MongoDB integration |
| Pydantic | Data validation |
| PyPDF | PDF resume text extraction |
| python-dotenv | Environment variable management |

## 📁 Project Structure

```text
AI-Interview-Assistant/
│
├── app.py
├── llm.py
├── prompts.py
├── database.py
├── resume_parser.py
├── skill_extractor.py
├── requirements.txt
├── .env
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone <your-github-repository-url>
cd AI-Interview-Assistant
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows**
```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root and add the credentials required by your application.

```env
GEMINI_API_KEY=your_gemini_api_key
MONGODB_URI=your_mongodb_connection_string
```

Make sure the variable names match those used in your Python files.

### 5. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🔄 Application Workflow

1. Select a technical topic and difficulty level or upload a resume.
2. Generate personalized interview questions using Gemini.
3. Submit answers for AI-powered evaluation.
4. Review scores, strengths and improvement suggestions.
5. Track performance through the dashboard and session history.

## ⚠️ Current Limitations

- Question and evaluation quality depends on the LLM response.
- Skill extraction currently uses keyword-based matching.
- Scanned PDFs require OCR support for text extraction.
- Gemini API availability and usage limits may affect functionality.

## 🔮 Future Improvements

- OCR support for scanned resumes.
- More advanced resume skill extraction.
- Reference-based answer evaluation.
- Enhanced performance analytics.
- RAG-based interview preparation using verified learning resources.

## 🔐 Security

- Store API keys and database credentials in environment variables.
- Never commit `.env` files or expose credentials publicly.
- Restrict access to database credentials.

## 👩‍💻 Author

**Arya Toraskar**

Built as a practical project to explore Generative AI, LLM integration, Python application development and database management.