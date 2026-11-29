"""Booking logic for a Telegram clinic booking bot. No network here; pure logic + sqlite storage."""
import sqlite3
from datetime import date, datetime, time, timedelta

SERVICES = ["كشف", "استشارة", "متابعة"]
SLOT_MINUTES = 30
OPEN_HOUR = 10
CLOSE_HOUR = 20
DAYS_AHEAD = 7


def available_days(today=None):
    today = today or date.today()
    return [today + timedelta(days=i) for i in range(DAYS_AHEAD)]


def slots_for_day(day):
    """All slot start times for a day."""
    start = datetime.combine(day, time(OPEN_HOUR))
    end = datetime.combine(day, time(CLOSE_HOUR))
    slots = []
    while start < end:
        slots.append(start.strftime("%H:%M"))
        start += timedelta(minutes=SLOT_MINUTES)
    return slots


class BookingStore:
    def __init__(self, path=":memory:"):
        self.conn = sqlite3.connect(path)
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS bookings ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT,"
            "chat_id INTEGER NOT NULL,"
            "name TEXT NOT NULL,"
            "service TEXT NOT NULL,"
            "day TEXT NOT NULL,"
            "slot TEXT NOT NULL,"
            "status TEXT NOT NULL DEFAULT 'confirmed')"
        )
        self.conn.commit()

    def book(self, chat_id, name, service, day, slot):
        """Book a slot. Returns booking id, or None if the slot is taken or invalid."""
        if service not in SERVICES:
            raise ValueError("unknown service")
        if slot not in slots_for_day(datetime.strptime(day, "%Y-%m-%d").date()):
            raise ValueError("invalid slot")
        taken = self.conn.execute(
            "SELECT 1 FROM bookings WHERE day=? AND slot=? AND status='confirmed'",
            (day, slot),
        ).fetchone()
        if taken:
            return None
        cur = self.conn.execute(
            "INSERT INTO bookings (chat_id, name, service, day, slot) VALUES (?,?,?,?,?)",
            (chat_id, name, service, day, slot),
        )
        self.conn.commit()
        return cur.lastrowid

    def free_slots(self, day):
        booked = {
            r[0]
            for r in self.conn.execute(
                "SELECT slot FROM bookings WHERE day=? AND status='confirmed'", (day,)
            )
        }
        return [s for s in slots_for_day(datetime.strptime(day, "%Y-%m-%d").date()) if s not in booked]

    def my_bookings(self, chat_id):
        return self.conn.execute(
            "SELECT id, name, service, day, slot FROM bookings WHERE chat_id=? AND status='confirmed' ORDER BY day, slot",
            (chat_id,),
        ).fetchall()

    def cancel(self, chat_id, booking_id):
        cur = self.conn.execute(
            "UPDATE bookings SET status='cancelled' WHERE id=? AND chat_id=? AND status='confirmed'",
            (booking_id, chat_id),
        )
        self.conn.commit()
        return cur.rowcount > 0
