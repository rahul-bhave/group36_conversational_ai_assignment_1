"""Unit tests - Member 1: intent classification and FAQ retrieval."""
from app.nlu.intent_classifier import IntentClassifier, rule_intent
from app.services.faq import FaqRetriever


def test_intent_model_core_intents():
    clf = IntentClassifier().fit()
    for text, label in [("please cancel my booking", "cancel"), ("is there car parking", "faq"),
                        ("I'd like to arrange a specialist appointment", "book"),
                        ("let me talk to a human", "handoff")]:
        assert clf.predict(text).label == label


def test_intent_rules_for_yes_no():
    assert rule_intent("yes please").label == "affirm"
    assert rule_intent("no, hilltop instead").label == "deny"
    assert rule_intent("riverside") is None


def test_faq_retrieval_is_grounded():
    faq = FaqRetriever()
    entry, score = faq.search("where can I park")
    assert entry["id"] == "FAQ-06" and score > 0.25
    assert faq.search("tell me a joke")[0] is None
