"""Unit tests - Member 2: entity extraction and date validation."""
import datetime as dt

from app.nlu import dates
from app.nlu.entities import EntityExtractor

TODAY = dt.date(2026, 12, 1)   # a Tuesday


def test_entities_normalise_surface_forms():
    ex = EntityExtractor()
    e = ex.extract("ref 2026 0003 for a bone doctor at lake view on 10 dec", TODAY)
    assert e["referral_code"] == "REF-2026-0003" and e["specialty"] == "orthopedics"
    assert e["location"] == "lakeview" and e["date"]["start"] == "2026-12-10"


def test_entities_typos_and_negation():
    ex = EntityExtractor()
    assert ex.extract("cardiolgy at hiltop", TODAY).items() >= {"specialty": "cardiology", "location": "hilltop"}.items()
    assert ex.extract("not riverside, lakeview", TODAY)["location"] == "lakeview"
    assert "location" not in ex.extract("I want to book a specialist appointment", TODAY)


def test_date_parser_edges():
    assert dates.parse_date("next monday", TODAY).start == dt.date(2026, 12, 7)
    assert dates.parse_date("5 jan", TODAY).start == dt.date(2027, 1, 5)       # rolls into next year
    assert dates.parse_date("31 feb", TODAY).error == "invalid_date"
    assert dates.parse_date("today", TODAY).error == "same_day"
    assert dates.parse_date("earliest available", TODAY).flexible
    assert dates.parse_date("may I book an appointment", TODAY) is None
    assert dates.parse_exact_time("3 pm") == "15:00"
