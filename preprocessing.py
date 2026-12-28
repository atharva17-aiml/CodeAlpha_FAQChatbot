import re
import nltk

from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import wordpunct_tokenize


def _ensure_nltk_resources() -> None:
    resources = [
        ("corpora/stopwords", "stopwords"),
        ("corpora/wordnet", "wordnet"),
        ("corpora/omw-1.4", "omw-1.4"),
    ]
    for resource_path, package_name in resources:
        try:
            nltk.data.find(resource_path)
        except LookupError:
            try:
                nltk.download(package_name, quiet=True)
            except Exception as exc:
                raise RuntimeError(
                    f"Missing NLTK resource '{package_name}' and automatic download failed. "
                    f"Run: python -m nltk.downloader {package_name}"
                ) from exc


class TextPreprocessor:

    def __init__(self):
        _ensure_nltk_resources()

        self.stop_words = set(stopwords.words("english"))

        important_words = {
            "no", "not", "nor",
            "never", "neither", "without"
        }
        self.stop_words -= important_words

        self.lemmatizer = WordNetLemmatizer()

    def clean_text(self, text):
        if not isinstance(text, str):
            raise TypeError("Input must be a string.")

        text = text.lower()
        text = re.sub(r"https?://\S+|www\.\S+", " ", text)
        text = re.sub(r"\S+@\S+\.\S+", " ", text)

        tokens = wordpunct_tokenize(text)
        tokens = [
            token for token in tokens
            if re.fullmatch(r"[a-z]+(?:'[a-z]+)?|\d+", token)
        ]

        processed_tokens = [
            self.lemmatizer.lemmatize(token)
            for token in tokens
            if token not in self.stop_words
        ]

        return " ".join(processed_tokens)


if __name__ == "__main__":
    processor = TextPreprocessor()

    test_questions = [
        "HOW MANY Projects Should I COMPLETE??",
        "What are the available AI tasks?",
        "How can I upload my projects to GitHub?",
        "I do NOT want to submit only one task!",
        "Are certificates provided after completion?"
    ]

    print("\n===== FAQ CHATBOT TEXT PREPROCESSING =====\n")
    for question in test_questions:
        cleaned = processor.clean_text(question)
        print("Original :", question)
        print("Processed:", cleaned)
        print("-" * 55) 