# StayEase — Hotel Reservation System (Python CLI)

A menu-driven Python 3 command-line hotel reservation system with CSV file persistence, GST billing, double-booking checks, optional ReportLab PDF reporting, and automated `unittest` tests.

**Links:** [Source Code](https://github.com/hemu1196/Hotel_Management_System_PY)

---

## Overview

Built as an academic Python project, StayEase lets managers inspect room availability (`Single`, `Double`, `Deluxe`), create and cancel reservations, calculate bills with 18% GST and a flat ₹500 service charge, view summary metrics, and export status reports. Records persist locally in `bookings.txt` (CSV format) — no external database server is required.

## Implemented Features

- **Room booking & inventory protection:** Computes remaining capacity dynamically from active (`CONFIRMED`) bookings.
- **CSV persistence (`bookings.txt`):** Columns: `booking_id,name,phone,email,room_type,guests,days,room_charge,gst,service_charge,grand_total,status`.
- **Booking lifecycle:** Supports `CONFIRMED`, `COMPLETED`, and `CANCELLED` statuses while preserving revenue history for completed stays.
- **Billing & invoices:** Computes room charge (`days × rate`), 18% GST, ₹500 service charge, and grand total.
- **Reporting:** Generates `report.pdf` via optional `reportlab`, falling back cleanly to `report.txt` when unavailable.

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Core | Python 3 (OOP, dataclasses, type hints) | Reservation logic and CLI menus |
| Storage | CSV (`bookings.txt`) | Local flat-file persistence |
| Reporting | ReportLab *(optional)* | PDF summary export with text fallback |
| Testing | Python `unittest` | Automated unit test suite |

## Getting Started

```bash
git clone https://github.com/hemu1196/Hotel_Management_System_PY.git
cd Hotel_Management_System_PY
python3 hotel_management.py
```

Optional PDF export support:
```bash
pip install reportlab
```

## Testing

```bash
python3 test_hotel_management.py
```
**Verified audit result (Dec 22, 2026):** `Ran 5 tests in 0.001s — OK`.  
Tests run against an isolated temporary file covering pricing/GST calculations, overcapacity blocking, and cancellations. See [`test_hotel_management.py`](test_hotel_management.py).

## Known Limitations

- Single-user local CLI with CSV storage (not suited for concurrent multi-user writes or networked access).
- No GitHub Actions CI workflow is configured yet.

## Author

**Hemachandra Pinjala** ([@hemu1196](https://github.com/hemu1196))

## License

No license file is currently included in this repository. All rights remain reserved by the author unless a license is explicitly added.
