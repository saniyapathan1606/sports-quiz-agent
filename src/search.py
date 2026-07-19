from ddgs import DDGS


def get_live_news(sport, max_results=3):
    query = f"{sport} latest news"

    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))

        if not results:
            return "No news found."

        news = []
        for result in results:
            title = result.get("title", "")
            body = result.get("body", "")
            news.append(f"{title}\n{body}")

        return "\n\n".join(news)

    except Exception as e:
        return f"Search Error: {e}"