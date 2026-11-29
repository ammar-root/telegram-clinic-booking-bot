# Telegram Clinic Booking Bot (Arabic)

A working sample Telegram bot that lets patients of a clinic or office book an
appointment in Arabic: pick a service, pick a day, pick a free time slot, type
your name, get a booking number. The same shape fits a pharmacy, a salon, or
any small office that takes appointments.

Sample project. Built with AI assistance as a small demonstration of an
automation workflow. Sample data is made up.

## Features

- Arabic interface, Telegram inline keyboards (no typing except the name).
- 30-minute slots, 10:00-20:00, next 7 days (easy to change in `booking.py`).
- Double booking is impossible: a taken slot disappears for everyone else.
- `/mine` lists your bookings, `/cancel <id>` cancels one.
- Bookings stored in sqlite. Python standard library only, no pip installs.

## Run it

1. On Telegram, message `@BotFather`, send `/newbot`, copy the token.
2. `BOT_TOKEN="123456:ABC..." python3 bot.py`
3. Message your bot and send `/start`.

## Tests

`python3 -m unittest test_booking` (7 tests: slot generation, booking,
double-booking rejection, cancellation, validation).

## Customising for a client

In `booking.py`: `SERVICES` (the offered services), `OPEN_HOUR` / `CLOSE_HOUR`,
`SLOT_MINUTES`, `DAYS_AHEAD`. Welcome text and messages live in `bot.py`.
