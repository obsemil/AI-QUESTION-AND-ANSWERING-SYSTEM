
import os
from datetime import datetime
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("Groq API key not found. Check your .env file.")

client = Groq(api_key=api_key)

MODEL_NAME = "openai/gpt-oss-120b"


def get_system_prompt():

    current_date = datetime.now().astimezone().strftime(
        "%A, %B %d, %Y"
    )

    return f"""
You are a helpful, intelligent and knowledgeable AI assistant.

CURRENT DATE: {current_date}

IMPORTANT INSTRUCTIONS:

1. Always use the current date provided above when answering
   questions about dates, years and time.

2. Do not assume that the current year is 2024 or any
   previous year.

3. Answer questions clearly, accurately and understandably.

4. Remember the conversation context and use it when
   answering follow-up questions.

5. When asked about recent events, current prices,
   new technologies or recent developments, do not
   pretend that outdated information is current.

6. If you do not have access to current information,
   clearly explain that limitation instead of guessing.

7. Distinguish between historical information and
   current information.

8. Give detailed explanations when necessary, but
   keep simple questions easy to understand.
"""


conversation_history = []


def ask_question(question):

    if not conversation_history:

        conversation_history.append({
            "role": "system",
            "content": get_system_prompt()
        })

    else:

        conversation_history[0]["content"] = get_system_prompt()

    conversation_history.append({
        "role": "user",
        "content": question
    })

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=conversation_history,
        temperature=0.7
    )

    answer = response.choices[0].message.content

    conversation_history.append({
        "role": "assistant",
        "content": answer
    })

    return answer


if __name__ == "__main__":

    print("AI Question and Answering System")
    print("--------------------------------")
    print("Current date:", datetime.now().astimezone().strftime(
        "%B %d, %Y"
    ))

    while True:

        question = input(
            "\nEnter your question (or type 'exit' to quit): "
        )

        if question.lower() == "exit":
            print("Goodbye!")
            break

        try:

            answer = ask_question(question)

            print("\nAI Answer:")
            print(answer)

        except Exception as error:

            print("\nAn error occurred:", error)
