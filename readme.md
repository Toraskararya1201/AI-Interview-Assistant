
# AI Interview Assistant

A Streamlit-based application designed to help users
prepare for technical interviews.

## Features

- Enter any technical topic.
- Select Beginner, Intermediate, or Advanced difficulty.
- Choose the number of questions.
- View questions with expected answers.
- View practical examples.
- Explore follow-up questions.
- Input validation and error handling.

## Technology Stack

- Python
- Streamlit
- Git and GitHub
- Python unittest

## Project Structure

AI-Interview-Assistant/
│
├── app.py
├── llm.py
├── mock_llm.py
├── prompts.py
├── test_llm.py
├── requirements.txt
├── .gitignore
└── README.md

## Installation

1. Clone the repository:

   git clone https://github.com/Toraskararya1201/AI-Interview-Assistant

2. Navigate to the project:

   cd AI-Interview-Assistant

3. Create a virtual environment:

   python -m venv venv

4. Activate the environment:

   Windows:
   venv\Scripts\activate

5. Install dependencies:

   pip install -r requirements.txt

## Run the Application

streamlit run app.py

## Run Tests

python -m unittest -v test_llm.py

## Current Implementation

The current version uses a mock response generator
to demonstrate the application workflow locally.

It does not currently generate answers using a live
LLM API.

## Future Improvements

- Integrate a permitted LLM API.
- Generate context-aware interview questions.
- Add question categories.
- Save interview practice history.
- Add user feedback and evaluation.
