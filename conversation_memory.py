
import re

from conversation_history import load_conversation_history


STOP_WORDS = {
    "what", "was", "were", "is", "are", "the", "a", "an",
    "we", "our", "you", "your", "did", "do", "does",
    "about", "please", "tell", "me", "can", "could",
    "would", "should", "and", "or", "to", "of", "in",
    "on", "for", "with", "from", "my", "last", "previous",
    "conversation", "discussion", "discuss", "remember",
    "recall", "continue", "again"
}


def get_words(text):

    words = re.findall(
        r"\b[a-zA-Z0-9]+\b",
        text.lower()
    )

    return {
        word for word in words
        if word not in STOP_WORDS and len(word) > 1
    }


def search_past_conversations(
    question,
    current_conversation_id=None,
    max_results=3
):

    history = load_conversation_history()

    if not history:
        return ""

    question_lower = question.lower()

    recent_phrases = [
        "last conversation",
        "previous conversation",
        "what did we discuss",
        "what were we discussing",
        "where did we stop",
        "where did we leave off",
        "continue our discussion",
        "what was our last",
        "what did we talk about"
    ]

    asking_about_last_conversation = any(
        phrase in question_lower
        for phrase in recent_phrases
    )

    previous_conversations = [
        conversation
        for conversation in history
        if conversation.get("id") != current_conversation_id
    ]

    if not previous_conversations:
        return (
            "There are no other saved conversations available "
            "to search yet."
        )

    previous_conversations.sort(
        key=lambda item: item.get("date", ""),
        reverse=True
    )

    question_words = get_words(question)

    scored_conversations = []

    for conversation in previous_conversations:

        documents = conversation.get("documents", [])

        messages = conversation.get("messages", [])

        document_text = " ".join(documents)

        all_message_text = " ".join(
            message.get("content", "")
            for message in messages
        )

        searchable_text = document_text + " " + all_message_text

        conversation_words = get_words(searchable_text)

        matching_words = question_words.intersection(
            conversation_words
        )

        score = len(matching_words)

        if asking_about_last_conversation:

            score += 100

        for document in documents:

            document_words = get_words(document)

            if question_words.intersection(document_words):
                score += 5

        scored_conversations.append({
            "score": score,
            "conversation": conversation
        })

    scored_conversations.sort(
        key=lambda item: (
            item["score"],
            item["conversation"].get("date", "")
        ),
        reverse=True
    )

    if asking_about_last_conversation:

        selected = scored_conversations[:1]

    else:

        selected = [
            item
            for item in scored_conversations
            if item["score"] > 0
        ][:max_results]

    if not selected:

        return (
            "No matching previous conversation was found "
            "in the saved conversation history."
        )

    memory_context = (
        "INFORMATION RETRIEVED FROM PREVIOUS CONVERSATIONS:\n"
        "Use this information to answer questions about past discussions. "
        "Do not claim that you cannot access saved conversations "
        "when relevant information is provided below.\n"
    )

    for number, item in enumerate(selected, start=1):

        conversation = item["conversation"]

        documents = conversation.get("documents", [])

        messages = conversation.get("messages", [])

        memory_context += (
            f"\n\nPREVIOUS CONVERSATION {number}\n"
            f"Date: {conversation.get('date', 'Unknown')}\n"
            f"Documents: {', '.join(documents) if documents else 'None'}\n"
        )

        for message in messages[-8:]:

            role = message.get("role", "")

            content = message.get("content", "")

            if role not in ["user", "assistant"]:
                continue

            content = content[:600]

            memory_context += (
                f"\n{role.upper()}: {content}\n"
            )

    return memory_context
