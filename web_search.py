
from ddgs import DDGS


CURRENT_INFORMATION_PHRASES = [
    "current affairs",
    "latest news",
    "breaking news",
    "news today",
    "today's news",
    "what is happening",
    "what's happening",
    "currently",
    "current president",
    "current prime minister",
    "current governor",
    "current minister",
    "latest developments",
    "recent developments",
    "latest update",
    "latest updates",
    "election results",
    "exchange rate",
    "fuel prices",
    "stock market",
    "inflation rate",
    "sports scores",
    "latest sports news",
    "weather today",
    "2025",
    "2026"
]


def should_search_web(question):

    question = question.lower().strip()

    if any(
        phrase in question
        for phrase in CURRENT_INFORMATION_PHRASES
    ):
        return True

    additional_patterns = [
        "who is the president",
        "who is the current",
        "what are the latest",
        "what happened today",
        "news in",
        "news from",
        "news about",
        "latest information about"
    ]

    return any(
        phrase in question
        for phrase in additional_patterns
    )


def search_web(question, max_results=6):

    results = []
    seen_urls = set()

    try:

        with DDGS() as ddgs:

            # Search recent news
            try:

                news_results = ddgs.news(
                    query=question,
                    region="wt-wt",
                    safesearch="moderate",
                    timelimit="m",
                    max_results=max_results
                )

                for item in news_results:

                    url = item.get("url", "")

                    if url and url not in seen_urls:

                        results.append({
                            "title": item.get(
                                "title", "Untitled"
                            ),
                            "body": item.get(
                                "body", ""
                            ),
                            "url": url,
                            "source": item.get(
                                "source", "News"
                            ),
                            "date": item.get(
                                "date", ""
                            )
                        })

                        seen_urls.add(url)

            except Exception as error:

                print("News search error:", error)

            # Search ordinary web pages
            try:

                web_results = ddgs.text(
                    query=question,
                    region="wt-wt",
                    safesearch="moderate",
                    max_results=max_results
                )

                for item in web_results:

                    url = item.get("href", "")

                    if url and url not in seen_urls:

                        results.append({
                            "title": item.get(
                                "title", "Untitled"
                            ),
                            "body": item.get(
                                "body", ""
                            ),
                            "url": url,
                            "source": "Web Search",
                            "date": ""
                        })

                        seen_urls.add(url)

            except Exception as error:

                print("Web search error:", error)

    except Exception as error:

        print("Search connection error:", error)

    # Prepare search information
    context = ""

    sources = []

    for number, result in enumerate(
        results[:12], start=1
    ):

        context += (
            f"\n\nSEARCH RESULT {number}\n"
            f"TITLE: {result['title']}\n"
            f"SOURCE: {result['source']}\n"
            f"DATE: {result['date']}\n"
            f"INFORMATION: {result['body']}\n"
            f"URL: {result['url']}\n"
        )

        sources.append({
            "title": result["title"],
            "url": result["url"]
        })

    return {
        "context": context,
        "sources": sources
    }


if __name__ == "__main__":

    print("AI WEB SEARCH SYSTEM")
    print("--------------------")

    while True:

        question = input(
            "\nEnter a search question (or type exit): "
        )

        if question.lower() == "exit":
            break

        if should_search_web(question):

            print("\nSearching the internet...")

            result = search_web(question)

            if result["context"]:

                print("\nSEARCH RESULTS:")
                print(result["context"])

            else:

                print("\nNo search results found.")

        else:

            print(
                "\nThis question does not require "
                "a current affairs search."
            )
