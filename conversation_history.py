
import json
import uuid
from pathlib import Path
from datetime import datetime


HISTORY_FILE = Path(__file__).parent / "conversation_history.json"


def load_conversation_history():

    if not HISTORY_FILE.exists():
        return []

    try:

        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            history = json.load(file)

    except (json.JSONDecodeError, OSError):
        return []

    changed = False

    for conversation in history:

        if not conversation.get("id"):
            conversation["id"] = str(uuid.uuid4())
            changed = True

        if "document_contents" not in conversation:
            conversation["document_contents"] = {}
            changed = True

        if "title" not in conversation:

            conversation["title"] = ""

            for message in conversation.get("messages", []):

                if message.get("role") == "user":

                    conversation["title"] = (
                        message.get("content", "")[:40]
                    )

                    break

            if not conversation["title"]:
                conversation["title"] = "New conversation"

            changed = True

    if changed:

        with open(HISTORY_FILE, "w", encoding="utf-8") as file:
            json.dump(history, file, indent=4, ensure_ascii=False)

    return history


def write_history(history):

    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=4, ensure_ascii=False)


def start_conversation(document_names=None, document_contents=None):

    history = load_conversation_history()

    conversation_id = str(uuid.uuid4())

    conversation = {
        "id": conversation_id,
        "title": "New conversation",
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "documents": document_names or [],
        "document_contents": document_contents or {},
        "messages": []
    }

    history.append(conversation)

    write_history(history)

    print("\nNew conversation started!")

    return conversation_id


def get_conversation(conversation_id):

    history = load_conversation_history()

    for conversation in history:

        if conversation.get("id") == conversation_id:
            return conversation

    return None


def rename_conversation(conversation_id, new_title):

    new_title = new_title.strip()

    if not new_title:
        raise ValueError("Conversation title cannot be empty.")

    history = load_conversation_history()

    for conversation in history:

        if conversation.get("id") == conversation_id:

            conversation["title"] = new_title[:80]

            write_history(history)

            return True

    raise ValueError("Conversation could not be found.")


def save_message(messages, conversation_id):

    history = load_conversation_history()

    for conversation in history:

        if conversation.get("id") == conversation_id:

            conversation["date"] = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            user_messages = [
                message.get("content", "")
                for message in messages
                if message.get("role") == "user"
            ]

            if user_messages and (
                not conversation.get("title")
                or conversation["title"] == "New conversation"
            ):

                conversation["title"] = user_messages[0][:40]

            conversation["messages"] = [
                message.copy()
                for message in messages
                if message.get("role") in ["user", "assistant"]
            ]

            break

    else:
        raise ValueError("Conversation could not be found.")

    write_history(history)

    print("\nConversation progress saved!")


def save_conversation(messages, conversation_id):

    save_message(messages, conversation_id)

    print("Conversation saved successfully!")


def delete_conversation(conversation_id):

    history = load_conversation_history()

    updated_history = [
        conversation
        for conversation in history
        if conversation.get("id") != conversation_id
    ]

    write_history(updated_history)


if __name__ == "__main__":

    history = load_conversation_history()

    print("CONVERSATION HISTORY")
    print("--------------------")

    if not history:

        print("No saved conversations yet.")

    else:

        for number, conversation in enumerate(history, start=1):

            print(f"\nConversation {number}")
            print("ID:", conversation["id"])
            print("Title:", conversation["title"])
            print("Date:", conversation["date"])
            print("Documents:", ", ".join(conversation["documents"]))
            print("Number of messages:", len(conversation["messages"]))
