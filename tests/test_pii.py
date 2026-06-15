from app.logging_config import scrub_event
from app.pii import scrub_text


def test_scrub_email() -> None:
    out = scrub_text("Email me at student@vinuni.edu.vn")
    assert "student@" not in out
    assert "REDACTED_EMAIL" in out


def test_scrub_event() -> None:
    event_dict = {
        "event": "User student@vinuni.edu.vn logged in",
        "payload": {
            "email": "test@domain.com",
            "phone": "0901234567",
            "credit_card": "4111-2222-3333-4444",
            "non_str": 123
        }
    }
    result = scrub_event(None, "info", event_dict)
    
    assert "student@" not in result["event"]
    assert "REDACTED_EMAIL" in result["event"]
    
    assert "test@domain.com" not in result["payload"]["email"]
    assert "REDACTED_EMAIL" in result["payload"]["email"]
    
    assert "0901234567" not in result["payload"]["phone"]
    assert "REDACTED_PHONE_VN" in result["payload"]["phone"]
    
    assert "4111" not in result["payload"]["credit_card"]
    assert "REDACTED_CREDIT_CARD" in result["payload"]["credit_card"]
    
    assert result["payload"]["non_str"] == 123

