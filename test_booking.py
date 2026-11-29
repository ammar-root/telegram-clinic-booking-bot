import unittest
from datetime import date
from booking import BookingStore, slots_for_day, available_days, SERVICES, SLOT_MINUTES, OPEN_HOUR, CLOSE_HOUR


class TestSlots(unittest.TestCase):
    def test_slot_count_matches_opening_hours(self):
        slots = slots_for_day(date(2026, 11, 30))
        expected = (CLOSE_HOUR - OPEN_HOUR) * 60 // SLOT_MINUTES
        self.assertEqual(len(slots), expected)
        self.assertEqual(slots[0], "10:00")
        self.assertEqual(slots[-1], "19:30")

    def test_available_days_count(self):
        days = available_days(date(2026, 11, 29))
        self.assertEqual(len(days), 7)
        self.assertEqual(days[0], date(2026, 11, 29))


class TestBooking(unittest.TestCase):
    def setUp(self):
        self.store = BookingStore()

    def test_book_and_list(self):
        bid = self.store.book(100, "أحمد", SERVICES[0], "2026-11-30", "10:00")
        self.assertIsNotNone(bid)
        rows = self.store.my_bookings(100)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][4], "10:00")

    def test_double_booking_rejected(self):
        self.assertIsNotNone(self.store.book(100, "أ", SERVICES[0], "2026-11-30", "10:00"))
        self.assertIsNone(self.store.book(200, "ب", SERVICES[1], "2026-11-30", "10:00"))
        self.assertNotIn("10:00", self.store.free_slots("2026-11-30"))

    def test_cancel_frees_slot(self):
        bid = self.store.book(100, "أ", SERVICES[0], "2026-11-30", "10:00")
        self.assertTrue(self.store.cancel(100, bid))
        self.assertIn("10:00", self.store.free_slots("2026-11-30"))
        self.assertEqual(self.store.my_bookings(100), [])

    def test_cancel_wrong_user(self):
        bid = self.store.book(100, "أ", SERVICES[0], "2026-11-30", "10:00")
        self.assertFalse(self.store.cancel(999, bid))

    def test_invalid_slot_and_service(self):
        with self.assertRaises(ValueError):
            self.store.book(100, "أ", SERVICES[0], "2026-11-30", "03:00")
        with self.assertRaises(ValueError):
            self.store.book(100, "أ", "عملية", "2026-11-30", "10:00")


if __name__ == "__main__":
    unittest.main()
