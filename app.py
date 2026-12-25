import os
from flask import Flask, render_template, request
from dotenv import load_dotenv
from pypdf import PdfReader
from groq import Groq

app = Flask(__name__)
load_dotenv()
# Paste your Groq API key here
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

pdf_text = ""
pdf_name = ""
chat_history = []


@app.route("/", methods=["GET", "POST"])
def home():
    global pdf_text, pdf_name, chat_history

    if request.method == "POST":
        # 1. Upload PDF
        if "pdf" in request.files:
            file = request.files["pdf"]
            if file.filename != "":
                pdf_name = file.filename
                chat_history = []

                reader = PdfReader(file)
                pdf_text = ""
                for page in reader.pages:
                    pdf_text += page.extract_text() or ""

        # 2. Ask a question
        elif "question" in request.form:
            question = request.form["question"]
            prompt = f"Answer based on this PDF:\n{pdf_text[:25000]}\n\nQuestion: {question}"

            chat_completion = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant that answers questions from the user's PDF."
                         "Answer clearly in plain text using short lines and simple '-' bullets.Put section headings on their own line ending with ':'. Do not use Markdown tables, **, or backticks."
                         "Answer questions using only provided PDF content."
                         "If the answer is not in the PDF, say that you cannot find it."
                         ,
                    },
                    {"role": "user", "content": prompt},
                ],
            )

            answer = chat_completion.choices[0].message.content
            chat_history.append(("You", question))
            chat_history.append(("AI", answer))

        # 3. Reset for a new PDF
        elif "reset" in request.form:
            pdf_text = ""
            pdf_name = ""
            chat_history = []

    return render_template("index.html", pdf_name=pdf_name, chat_history=chat_history)


if __name__ == "__main__":
    app.run(debug=True)