import os
from dotenv import load_dotenv
from anthropic import Anthropic
from embedding import retrieve_chunks

# Load API key from .env
load_dotenv(override=True)

api_key = os.getenv("ANTHROPIC_API_KEY")

# Connect to Claude API
client = Anthropic(api_key=api_key)

def generate_answer(question, context):
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=500,
        messages=[
            {
                "role": "user",
                "content": f"""
                Besvar spørgsmålet på dansk udelukkende ud fra informationen nedenfor.

                Regler:
                - Brug kun information fra den givne kontekst.
                - Tilføj ikke viden fra din egen træning.
                - Opfind ikke fakta eller detaljer.
                - Hvis konteksten ikke indeholder tilstrækkelig information til at besvare spørgsmålet, skal du tydeligt sige det.
                - Skriv et klart og sammenhængende svar.
                - Angiv kilden efter hver relevant oplysning i formatet: (Kilde: filnavn, side X).
                - Brug kun de kildeoplysninger, der står i konteksten.

                Information:
                {context}

                Spørgsmål:
                {question}
                """
            }
        ]
    )

    answer = message.content[0].text

    return answer

def answer_question(question):
    # Find de mest relevante tekststykker
    retrieved_chunks = retrieve_chunks(question, top_k=10)

    # Saml tekststykkerne til én tekst med kildeoplysninger
    context = "\n\n".join(
        f"Kilde: {chunk['filename']}, side {chunk['page_number']}\n"
        f"Tekst: {chunk['text']}"
        for chunk in retrieved_chunks
    )

    # Få Claude til at skrive svaret
    answer = generate_answer(question, context)

    return answer

if __name__ == "__main__":

    # Test complete RAG pipeline
    question = "Hvilke udfordringer skaber den grønne omstilling for elsystemet?"

    # Retrieve relevant chunks
    retrieved_chunks = retrieve_chunks(question, top_k=10)

    # Show retrieved chunks
    for chunk in retrieved_chunks:
        print("\nFil:", chunk["filename"])
        print("Side:", chunk["page_number"])
        print("Tekst:", chunk["text"])

    # Combine retrieved chunks with source information
    context = "\n\n".join(
        f"Kilde: {chunk['filename']}, side {chunk['page_number']}\n"
        f"Tekst: {chunk['text']}"
        for chunk in retrieved_chunks
    )

    # Generate answer using Claude
    answer = generate_answer(question, context)

    print("Spørgsmål:", question)
    print("\nSvar fra Claude:")
    print(answer)