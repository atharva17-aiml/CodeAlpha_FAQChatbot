import json

with open("faqs.json", "r", encoding="utf-8") as file:
    faqs = json.load(file)

assert isinstance(faqs, list) and len(faqs) > 0, "faqs.json must be a non-empty list"

seen_ids = set()
variation_count = 0
categories = set()

for faq in faqs:
    for key in ("id", "category", "questions", "answer"):
        assert key in faq, f"Missing '{key}' in FAQ entry: {faq}"
    faq_id = faq["id"]
    assert faq_id not in seen_ids, f"Duplicate FAQ id: {faq_id}"
    seen_ids.add(faq_id)

    assert isinstance(faq["answer"], str) and faq["answer"].strip(), f"Empty answer for id {faq_id}"
    assert isinstance(faq["questions"], list) and len(faq["questions"]) > 0, f"No questions for id {faq_id}"
    for q in faq["questions"]:
        assert isinstance(q, str) and q.strip(), f"Empty question in id {faq_id}"
        variation_count += 1

    categories.add(faq["category"])

print("FAQ dataset validated successfully!")
print("Total FAQs:", len(faqs))
print("Total question variations:", variation_count)
print("Available categories:", sorted(categories))