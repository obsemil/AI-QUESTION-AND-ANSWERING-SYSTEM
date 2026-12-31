
from document_reader import read_document
from model import client, MODEL_NAME
from document_selector import select_documents
from conversation_history import (
    start_conversation,
    save_message,
    save_conversation
)
from pathlib import Path


def create_document_conversation(documents):

    document_content = ""

    for document_name, document_text in documents:

        document_content += (
            f"\n\nDOCUMENT NAME: {document_name}\n"
            f"{document_text}\n"
        )

    messages = [
        {
            "role": "system",
            "content": (
                "You are an AI document question-answering assistant. "
                "Answer questions using only the information provided "
                "in the loaded documents. "
                "Identify which document supports your answer when appropriate. "
                "If the information is not available, say so. "
                "Explain answers clearly and simply. "
                "Remember previous questions and answers."
                "\n\nDOCUMENT CONTENT:\n"
                + document_content
            )
        }
    ]

    return messages


def ask_document_question(messages, question):

    messages.append({
        "role": "user",
        "content": question
    })

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        temperature=0.3
    )

    answer = response.choices[0].message.content

    messages.append({
        "role": "assistant",
        "content": answer
    })

    return answer


if __name__ == "__main__":

    print("AI MULTIPLE DOCUMENT QUESTION AND ANSWERING SYSTEM")
    print("--------------------------------------------------")

    print("\nOpening document selector...")

    selected_files = select_documents()

    documents = []
    document_names = []

    for file_path in selected_files:

        try:

            document_text = read_document(file_path)

            document_name = Path(file_path).name

            documents.append((document_name, document_text))
            document_names.append(document_name)

            print(f"\n{document_name} loaded successfully!")

        except Exception as error:

            print(f"\nCould not load {file_path}: {error}")

    if not documents:

        print("\nNo supported documents were loaded. Goodbye!")

    else:

        messages = create_document_conversation(documents)

        conversation_id = start_conversation(document_names)

        print("\n-----------------------------------------")
        print(f"Total documents loaded: {len(documents)}")
        print("Your AI is ready!")
        print("Type 'exit' to quit.")
        print("-----------------------------------------")

        while True:

            question = input("\nEnter your question: ")

            if question.lower().strip() == "exit":

                save_conversation(messages, conversation_id)

                print("Goodbye!")
                break

            if not question.strip():

                print("Please enter a question.")

                continue

            try:

                answer = ask_document_question(messages, question)

                print("\nAI Answer:")
                print("-----------------------------------------")
                print(answer)
                print("-----------------------------------------")

                save_message(messages, conversation_id)

            except Exception as error:

                print("\nAn error occurred:", error)
