"""Временный read-only API для снимка реального интерфейса карточки клиента."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

ADMIN = {
    "id": 1,
    "email": "admin@kivana.ru",
    "full_name": "Администратор",
    "phone": None,
    "role": "admin",
    "email_verified_at": "2026-01-10T09:00:00+03:00",
    "created_at": "2026-01-10T09:00:00+03:00",
}
ROOM = {
    "id": 4,
    "slug": "semeyny",
    "name": "Семейный",
    "description": "Просторный номер для отдыха всей семьёй.",
    "price_per_night": 7800,
    "capacity": 4,
    "area": 32,
    "amenities": ["Wi-Fi", "Кондиционер"],
    "image": "/images/rooms/semeyny.jpg",
    "is_available": True,
}
CLIENT = {
    "id": 1,
    "email": "anna@demo.kivana.ru",
    "full_name": "Анна Лебедева",
    "phone": "+7 900 111-22-33",
    "crm_status": "vip",
    "crm_note": "Предпочитает высокий этаж и номер с видом на набережную.",
    "created_at": "2026-02-12T13:20:00+03:00",
    "last_activity_at": "2026-12-15T18:45:00+03:00",
    "stays": 4,
    "nights": 14,
    "revenue": 109200,
    "last_stay_at": "2026-11-18",
    "segment": "regular",
}
BOOKINGS = [
    {
        "id": 128,
        "room": {"slug": "semeyny", "name": "Семейный"},
        "guest_name": "Анна Лебедева",
        "phone": "+7 900 111-22-33",
        "check_in": "2027-01-24",
        "check_out": "2027-01-27",
        "guests": 3,
        "comment": "Детская кроватка",
        "status": "confirmed",
        "display_status": "confirmed",
        "nights": 3,
        "price_per_night": 7800,
        "discount": 2340,
        "total_price": 21060,
        "promo": {"code": "ANNA-10", "title": "Персональная скидка 10%"},
        "reasons": [],
        "created_at": "2026-12-15T18:45:00+03:00",
        "cancelled_at": None,
        "reason_codes": [],
        "user": {"id": 1, "email": CLIENT["email"], "full_name": CLIENT["full_name"], "crm_status": "vip"},
        "decided_by": "admin",
        "cancelled_by": None,
    },
    {
        "id": 97,
        "room": {"slug": "lyuks", "name": "Люкс"},
        "guest_name": "Анна Лебедева",
        "phone": "+7 900 111-22-33",
        "check_in": "2026-11-15",
        "check_out": "2026-11-18",
        "guests": 2,
        "comment": None,
        "status": "confirmed",
        "display_status": "completed",
        "nights": 3,
        "price_per_night": 10500,
        "discount": 0,
        "total_price": 31500,
        "promo": None,
        "reasons": [],
        "created_at": "2026-10-28T11:10:00+03:00",
        "cancelled_at": None,
        "reason_codes": [],
        "user": {"id": 1, "email": CLIENT["email"], "full_name": CLIENT["full_name"], "crm_status": "vip"},
        "decided_by": "admin",
        "cancelled_by": None,
    },
]
PROMOS = [
    {
        "id": 17,
        "code": "ANNA-10",
        "title": "Персональная скидка 10%",
        "description": "Специальное предложение для Анны Лебедевой.",
        "kind": "percent",
        "value": 10,
        "valid_from": "2026-12-01",
        "valid_to": "2027-03-01",
        "min_nights": 3,
        "room_id": None,
        "room": None,
        "is_personal": True,
        "is_active": True,
        "created_at": "2026-12-01T10:00:00+03:00",
        "user": {"id": 1, "email": CLIENT["email"], "full_name": CLIENT["full_name"], "crm_status": "vip"},
        "in_use": True,
        "bookings_count": 1,
    }
]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        payloads = {
            "/api/auth/me": ADMIN,
            "/api/admin/clients/1": {"client": CLIENT, "bookings": BOOKINGS, "promos": PROMOS},
            "/api/rooms": [ROOM],
        }
        if path not in payloads:
            self.send_error(404)
            return
        body = json.dumps(payloads[path], ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        print(fmt % args, flush=True)


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
