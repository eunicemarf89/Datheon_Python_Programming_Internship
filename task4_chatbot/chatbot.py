"""Rule-based terminal assistant that answers common questions."""
import json
import re
from pathlib import Path

FAQ_FILE = Path(__file__).with_name("faq.json")
EXIT_WORDS = {"bye", "exit", "quit"}
FALLBACK = ("Sorry, I did not understand. Try asking about hours, "
            "submission, certificates or tasks.")


def load_data(path=FAQ_FILE):
    """Read greetings and questions from the JSON file."""
    with open(path, encoding="utf-8") as file:
        data = json.load(file)
    if "greetings" not in data or "faqs" not in data:
        raise ValueError("faq.json needs 'greetings' and 'faqs'.")
    return data


def normalise(text):
    """Lowercase the text and remove punctuation and extra spaces."""
    text = re.sub(r"[^a-z0-9\s]", " ", text.lower())
    return " ".join(text.split())


def is_greeting(message, greetings):
    """True if a whole greeting appears in the message."""
    return any(re.search(rf"\b{re.escape(g)}\b", message)
               for g in greetings)


def find_answer(message, faqs):
    """Return the answer with the most keyword matches, or None."""
    words = set(message.split())
    best_score, best_answer = 0, None
    for faq in faqs:
        score = len(words & set(faq["keywords"]))
        if score > best_score:
            best_score, best_answer = score, faq["answer"]
    return best_answer


def reply(text, data):
    """Return (response, keep_chatting) for one user message."""
    message = normalise(text)
    if not message:
        return "Please type a question.", True
    if message in EXIT_WORDS:
        return "Goodbye! Have a great day.", False
    answer = find_answer(message, data["faqs"])
    if answer:
        return answer, True
    if is_greeting(message, data["greetings"]):
        return "Hello! How can I help you today?", True
    if "thank" in message:
        return "You are welcome!", True
    return FALLBACK, True


def main():
    """Chat until the user says bye, exit or quit."""
    try:
        data = load_data()
    except (OSError, ValueError) as error:
        print("Cannot start:", error)
        return
    print("Bot: Hi! Ask me a question, or type bye to leave.")
    keep_chatting = True
    while keep_chatting:
        try:
            text = input("You: ")
        except (KeyboardInterrupt, EOFError):
            text = "bye"
        response, keep_chatting = reply(text, data)
        print("Bot:", response)


if __name__ == "__main__":
    main()
