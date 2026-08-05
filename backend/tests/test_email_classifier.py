
from app.integrations.email.classifier import classify_email

def test_classify_interview():
    cat, conf = classify_email("Interview invitation from Acme", "We would like to schedule an interview next week")
    assert cat == "interview"
    assert conf > 0.5

def test_classify_rejection():
    cat, _ = classify_email("Update on your application", "Unfortunately we are not moving forward")
    assert cat == "rejection"
