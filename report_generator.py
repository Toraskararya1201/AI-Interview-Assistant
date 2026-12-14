
from fpdf import FPDF
from datetime import datetime


def generate_evaluation_pdf(topic, difficulty, questions, evaluations):

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Helper function for safe text wrapping
    def write_text(text, height=7):
        text = str(text) if text is not None else ""
        pdf.multi_cell(
            0,
            height,
            text,
            wrapmode="CHAR"
        )

    # TITLE
    pdf.set_font("Helvetica", "B", 18)
    write_text("AI Interview Evaluation Summary", 10)

    pdf.ln(5)

    # SESSION DETAILS
    pdf.set_font("Helvetica", size=11)

    write_text(f"Topic: {topic}")
    write_text(f"Difficulty: {difficulty}")
    write_text(
        f"Date: {datetime.now().strftime('%d-%m-%Y %H:%M')}"
    )

    pdf.ln(5)

    # SCORE SUMMARY
    scores = [
        item.get("score", 0)
        for item in evaluations.values()
    ]

    average = sum(scores) / len(scores) if scores else 0

    pdf.set_font("Helvetica", "B", 13)
    write_text(f"Average Score: {average:.2f}/10", 9)

    write_text(
        f"Questions Evaluated: {len(scores)}/{len(questions)}"
    )

    pdf.ln(5)

    # QUESTION-WISE EVALUATION
    for index, question in enumerate(questions):

        if index > 0:
            pdf.ln(5)

        pdf.set_font("Helvetica", "B", 12)
        write_text(
            f"Question {index + 1}: {question.get('question', '')}",
            8
        )

        # Evaluations use 1-based question numbers
        evaluation = evaluations.get(index + 1)

        if evaluation:

            pdf.set_font("Helvetica", "B", 10)
            write_text(
                f"Score: {evaluation.get('score', 0)}/10"
            )

            pdf.set_font("Helvetica", size=10)

            write_text(
                f"Your Answer: {question.get('user_answer', 'Not available')}"
            )

            write_text(
                f"Strengths: {evaluation.get('strengths', '')}"
            )

            write_text(
                f"Improvements: {evaluation.get('improvements', '')}"
            )

            write_text(
                f"Better Answer: {evaluation.get('better_answer', '')}"
            )

        else:

            pdf.set_font("Helvetica", "I", 10)
            write_text("Not evaluated yet.")

    return bytes(pdf.output())
