"""Unit tests - Member 3: mock backend services (slots, referrals, bookings)."""
import datetime as dt

import pytest

from app.services.bookings import BookingError, BookingStore
from app.services.referrals import ReferralService
from app.services.slots import SlotService

TODAY = dt.date(2026, 12, 1)
WED = dt.date(2026, 12, 2)


def test_slots_are_deterministic_and_respect_rota():
    a = SlotService(BookingStore(":memory:")).find("cardiology", "riverside", WED, 1)
    b = SlotService(BookingStore(":memory:")).find("cardiology", "riverside", WED, 1)
    assert a == b and len(a) > 0
    svc = SlotService(BookingStore(":memory:"))
    assert svc.find("cardiology", "riverside", dt.date(2026, 12, 6), 1) == []      # Sunday
    assert svc.find("neurology", "lakeview", WED, 14) == []                         # not offered there


def test_referral_validation_statuses():
    referrals = ReferralService(BookingStore(":memory:"))
    expected = {"REF-2026-0001": "ok", "REF-2026-9999": "not_found", "REF-2026-0007": "expired",
                "REF-2026-0008": "used", "REF-2026-0009": "cancelled"}
    for code, status in expected.items():
        assert referrals.check(code, TODAY).status == status


def test_booking_blocks_double_booking_and_referral_reuse():
    store = BookingStore(":memory:")
    slots, referrals = SlotService(store), ReferralService(store)
    first, second = slots.find("cardiology", "riverside", WED, 1)[:2]
    booking_id = store.create("s1", "REF-2026-0001", first)
    assert booking_id.startswith("APT-") and not slots.is_free(first)
    with pytest.raises(BookingError):                       # same slot, different patient
        store.create("s2", "REF-2026-0010", first)
    with pytest.raises(BookingError):                       # same referral, different slot
        store.create("s2", "REF-2026-0001", second)
    assert referrals.check("REF-2026-0001", TODAY).status == "used"
    assert referrals.check("REF-2026-0001", TODAY, ignore_booking=booking_id).status == "ok"   # reschedule path
    assert store.cancel(booking_id) and slots.is_free(first)
    assert referrals.check("REF-2026-0001", TODAY).status == "ok"
