from fastapi import FastAPI
from generation import answer_question

app = FastAPI()

@app.get("/ask")
def ask(question: str):
    answer = answer_question(question)
    return {"question": question, "answer": answer}