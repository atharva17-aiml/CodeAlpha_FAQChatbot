import json

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from preprocessing import TextPreprocessor


class FAQChatbot:

    def __init__(
        self,
        faq_file="faqs.json",
        threshold=0.20,
        warning_threshold=0.55
    ):
        self.faq_file = faq_file
        self.threshold = threshold
        self.warning_threshold = warning_threshold

        self.processor = TextPreprocessor()

        self.faqs = []
        self.questions = []
        self.faq_mapping = []

        self.vectorizer = TfidfVectorizer(
            stop_words=None,
            ngram_range=(1, 2),
            sublinear_tf=True
        )
        self.faq_vectors = None

        self.load_faqs()
        self.train_chatbot()

    def load_faqs(self):
        with open(self.faq_file, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list) or not data:
            raise ValueError("FAQ dataset must be a non-empty JSON list.")

        seen_ids = set()
        required_keys = {"id", "category", "questions", "answer"}

        for faq in data:
            if not isinstance(faq, dict) or not required_keys.issubset(faq.keys()):
                raise ValueError(f"Malformed FAQ entry: {faq!r}")

            faq_id = faq["id"]
            if faq_id in seen_ids:
                raise ValueError(f"Duplicate FAQ id found: {faq_id}")
            seen_ids.add(faq_id)

            if not isinstance(faq["questions"], list) or not isinstance(faq["answer"], str):
                raise ValueError(f"Invalid types in FAQ id {faq_id}")

            self.faqs.append(faq)

            for question in faq["questions"]:
                if not isinstance(question, str):
                    continue
                cleaned_question = self.processor.clean_text(question)
                if cleaned_question:
                    self.questions.append(cleaned_question)
                    self.faq_mapping.append(faq)

        if not self.questions:
            raise ValueError("No valid FAQ questions found.")

    def train_chatbot(self):
        self.faq_vectors = self.vectorizer.fit_transform(self.questions)

        print("FAQ chatbot initialized successfully!")
        print("Total FAQs:", len(self.faqs))
        print("Total question variations:", len(self.questions))

    def get_response(self, user_question, top_k=3):
        if not isinstance(user_question, str) or not user_question.strip():
            return {
                "answer": "Please enter a valid question.",
                "category": "General",
                "similarity": 0.0,
                "matched": False,
                "low_confidence": False,
                "alternatives": []
            }

        cleaned_question = self.processor.clean_text(user_question)

        if not cleaned_question:
            return {
                "answer": "Please enter a meaningful question.",
                "category": "General",
                "similarity": 0.0,
                "matched": False,
                "low_confidence": False,
                "alternatives": []
            }

        user_vector = self.vectorizer.transform([cleaned_question])
        similarities = cosine_similarity(user_vector, self.faq_vectors).flatten()
        ranked_indices = similarities.argsort()[::-1]

        unique_matches = []
        seen_ids = set()

        for idx in ranked_indices:
            faq = self.faq_mapping[idx]
            faq_id = faq["id"]

            if faq_id in seen_ids:
                continue

            seen_ids.add(faq_id)
            unique_matches.append({
                "id": faq_id,
                "category": faq["category"],
                "answer": faq["answer"],
                "similarity": float(similarities[idx])
            })

            if len(unique_matches) >= top_k:
                break

        best_match = unique_matches[0]
        best_score = best_match["similarity"]

        if best_score < self.threshold:
            return {
                "answer": (
                    "Sorry, I couldn't find a relevant answer. "
                    "Please try asking differently or contact CodeAlpha."
                ),
                "category": "Unmatched",
                "similarity": best_score,
                "matched": False,
                "low_confidence": False,
                "alternatives": []
            }

        alternatives = [
            item for item in unique_matches[1:]
            if item["similarity"] >= self.threshold
        ]

        return {
            "answer": best_match["answer"],
            "category": best_match["category"],
            "similarity": best_score,
            "matched": True,
            "low_confidence": best_score < self.warning_threshold,
            "alternatives": alternatives
        }


if __name__ == "__main__":
    chatbot = FAQChatbot()

    print("\n===== CODEALPHA FAQ CHATBOT =====")
    while True:
        user_input = input("\nYou: ")

        if user_input.lower() in ["exit", "quit", "bye"]:
            print("Chatbot: Goodbye!")
            break

        result = chatbot.get_response(user_input)

        print("\nChatbot:", result["answer"])
        print("Category:", result["category"])
        print("Similarity:", round(result["similarity"] * 100, 2), "%")
        if result["low_confidence"]:
            print("Note: Moderate match; verify exceptions with CodeAlpha.")