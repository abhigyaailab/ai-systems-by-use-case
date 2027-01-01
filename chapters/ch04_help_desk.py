"""Chapter 4: answer only what the help pages support, otherwise hand over."""


def squash(text):
    return " ".join(text.lower().split())


def check_answer(draft, pages):
    """draft = {"answer", "page", "quote"} from the model.

    The quote must really be on the page. This proves the source exists.
    It does not prove that the answer follows from it, so test that separately.
    """
    page = pages.get(draft.get("page"))
    quote = squash(draft.get("quote") or "")
    if page is None or len(quote.split()) < 3 or quote not in squash(page):
        return {"action": "hand_over", "reason": "no supporting quote"}
    return {"action": "reply", "answer": draft["answer"], "source": draft["page"]}


if __name__ == "__main__":
    pages = {"returns": "You can return an item within 30 days of delivery."}
    print(check_answer({"answer": "30 days.", "page": "returns",
                        "quote": "within 30 days of delivery"}, pages))
    print(check_answer({"answer": "60 days.", "page": "returns",
                        "quote": "within 60 days of delivery"}, pages))
