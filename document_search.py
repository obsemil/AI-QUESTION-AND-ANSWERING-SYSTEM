
import re
from collections import Counter


STOP_WORDS = {
    "what", "is", "in", "the", "a", "an", "of",
    "and", "or", "please", "me", "tell", "about",
    "explain", "can", "you", "to", "for", "how",
    "does", "do", "did", "was", "were", "are",
    "this", "that", "it", "with", "from", "on",
    "which", "who", "when", "where", "why"
}


def get_words(text):

    words = re.findall(
        r"\b[a-zA-Z0-9]+\b",
        text.lower()
    )

    return [
        word for word in words
        if word not in STOP_WORDS and len(word) > 1
    ]


def split_into_chunks(text, chunk_size=1200):

    chunks = []

    current_chunk = ""
    current_source = "Unknown location"

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        is_source_marker = (
            line.startswith("PAGE ")
            or line.startswith("SLIDE ")
            or line.startswith("SECTION:")
            or line.startswith("TABLE ")
        )

        if is_source_marker:

            if current_chunk:

                chunks.append({
                    "text": current_chunk,
                    "source": current_source
                })

                current_chunk = ""

            current_source = line

            continue

        if len(line) > chunk_size:

            if current_chunk:

                chunks.append({
                    "text": current_chunk,
                    "source": current_source
                })

                current_chunk = ""

            for start in range(0, len(line), chunk_size):

                chunks.append({
                    "text": line[start:start + chunk_size],
                    "source": current_source
                })

            continue

        if len(current_chunk) + len(line) > chunk_size:

            if current_chunk:

                chunks.append({
                    "text": current_chunk,
                    "source": current_source
                })

            current_chunk = line

        else:

            if current_chunk:
                current_chunk += "\n" + line

            else:
                current_chunk = line

    if current_chunk:

        chunks.append({
            "text": current_chunk,
            "source": current_source
        })

    return chunks


def calculate_score(question_words, chunk_text, question):

    chunk_words = get_words(chunk_text)

    word_counts = Counter(chunk_words)

    matching_words = set(question_words).intersection(
        chunk_words
    )

    score = 0

    for word in matching_words:

        score += 1

        if word_counts[word] > 1:
            score += 0.5

    question_phrase = question.lower().strip()

    if question_phrase and question_phrase in chunk_text.lower():
        score += 10

    if question_words:

        coverage = len(matching_words) / len(question_words)

        score += coverage * 3

    return score


def search_documents(question, documents, max_results=5):

    question_words = get_words(question)

    if not question_words:
        return ""

    results = []

    for document_name, document_text in documents:

        chunks = split_into_chunks(document_text)

        for chunk in chunks:

            score = calculate_score(
                question_words,
                chunk["text"],
                question
            )

            if score > 0:

                results.append({
                    "score": score,
                    "name": document_name,
                    "source": chunk["source"],
                    "text": chunk["text"]
                })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    selected_results = []

    total_characters = 0

    seen_results = set()

    for result in results:

        if len(selected_results) >= max_results:
            break

        unique_key = (
            result["name"],
            result["source"],
            result["text"]
        )

        if unique_key in seen_results:
            continue

        if total_characters + len(result["text"]) > 5000:
            continue

        selected_results.append(result)

        seen_results.add(unique_key)

        total_characters += len(result["text"])

    if not selected_results:
        return ""

    context = ""

    for number, result in enumerate(selected_results, start=1):

        context += (
            f"\n\nRELEVANT SECTION {number}\n"
            f"DOCUMENT: {result['name']}\n"
            f"SOURCE LOCATION: {result['source']}\n"
            f"CONTENT:\n{result['text']}"
        )

    return context


if __name__ == "__main__":

    print("DOCUMENT SEARCH SYSTEM")
    print("----------------------")

    sample_documents = [
        (
            "Sample Document",
            "PAGE 1\n"
            "Artificial intelligence allows computers to perform "
            "tasks that normally require human intelligence.\n"
            "PAGE 2\n"
            "Machine learning is a branch of artificial intelligence."
        )
    ]

    question = input("\nEnter your question: ")

    result = search_documents(
        question,
        sample_documents
    )

    if result:

        print("\nRelevant information found:")
        print(result)

    else:

        print("\nNo relevant information was found.")
