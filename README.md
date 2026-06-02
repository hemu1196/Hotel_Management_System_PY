# StayEase Hotel Reservation System

A professional, menu-driven Hotel Reservation System developed in **Python 3**. The application allows managers to check room availability, record guest reservations, apply tax and service charge calculations, search customer databases, handle booking cancellations, and review hotel performance metrics from a central administrative dashboard.

---

## 🚀 Key Features

* **Room Booking & Allocation**: Easily register new customer stays for different room types (`Single`, `Double`, `Deluxe`).
* **Persistent Text File Storage**: All records are saved locally in a structured CSV format in `bookings.txt`, ensuring durability across restarts.
* **Double-Booking Protection**: Room inventory left is computed dynamically from active bookings, preventing over-booking.
* **Financial Calculations**: Automatically computes Room Charge (`days * price`), 18% GST, flat ₹500 service charge, and Grand Totals.
* **Interactive Hotel Dashboard**: Offers high-level metrics including total reservation counts, cancellation ratios, vacancies, and total revenue metrics.
* **Professional Invoice Layout**: Prints stylized booking receipts and invoices matching professional design formats.
* **Defensive PDF Reporting**: Generates a clean executive status PDF (`report.pdf`) on demand using ReportLab. Safe fallback to a formatted text report (`report.txt`) if the PDF engine is not installed locally.

---

## 💾 Relational Database Schema (bookings.txt)

The file storage maps the following columns:
```
booking_id,name,phone,email,room_type,guests,days,room_charge,gst,service_charge,grand_total,status
```

* **Status Values**:
  * `CONFIRMED`: Active check-in occupying room inventory.
  * `COMPLETED`: Completed stay. The guest has checked out, releasing the room, while financial stats remain preserved in total revenue calculations.
  * `CANCELLED`: Cancelled reservation. The room is released, and stats are indexed for cancellation metrics.

---

## 🛠️ Tech Stack

* **Language**: Python 3 (Object-Oriented Programming, Dataclasses, Type Hinting)
* **File Handling**: Standard CSV parsing
* **Report Engine**: ReportLab (optional, fallback to structured ASCII text reports)

---

## 🚀 Running the Project

### Running the CLI Application
1. Navigate to the directory:
   ```bash
   cd StayEase-Hotel-Reservation-System
   ```
2. Start the interactive console interface:
   ```bash
   python3 hotel_management.py
   ```

### Generating PDF Reports
Install ReportLab dependencies:
```bash
pip install reportlab
```
Then select option `8` inside the application menu to generate `report.pdf`. If ReportLab is not installed, the application will fallback to generating `report.txt`.
