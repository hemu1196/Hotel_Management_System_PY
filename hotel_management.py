import os
import sys
import csv
from dataclasses import dataclass
from typing import List, Optional, Dict, Tuple

# ANSI Colors for CLI
COLOR_RESET = "\033[0m"
COLOR_HEADER = "\033[95m"
COLOR_BLUE = "\033[94m"
COLOR_GREEN = "\033[92m"
COLOR_YELLOW = "\033[93m"
COLOR_RED = "\033[91m"
COLOR_BOLD = "\033[1m"

BOOKINGS_FILE = "bookings.txt"
REPORT_PDF_FILE = "report.pdf"
REPORT_TXT_FILE = "report.txt"


@dataclass
class RoomType:
    """Represents a room type category with its pricing and total capacity."""
    name: str
    price: int
    total_capacity: int


@dataclass
class Booking:
    """Represents a customer reservation record."""
    booking_id: int
    name: str
    phone: str
    email: str
    room_type: str
    guests: int
    days: int
    room_charge: int
    gst: int
    service_charge: int
    grand_total: int
    status: str  # "CONFIRMED", "COMPLETED", "CANCELLED"

    @classmethod
    def from_row(cls, row: dict) -> 'Booking':
        """Constructs a Booking instance from a CSV data dictionary."""
        return cls(
            booking_id=int(row["booking_id"]),
            name=row["name"],
            phone=row["phone"],
            email=row["email"],
            room_type=row["room_type"],
            guests=int(row["guests"]),
            days=int(row["days"]),
            room_charge=int(row["room_charge"]),
            gst=int(row["gst"]),
            service_charge=int(row["service_charge"]),
            grand_total=int(row["grand_total"]),
            status=row["status"]
        )

    def to_row(self) -> dict:
        """Converts the Booking instance back to a CSV dictionary format."""
        return {
            "booking_id": self.booking_id,
            "name": self.name,
            "phone": self.phone,
            "email": self.email,
            "room_type": self.room_type,
            "guests": self.guests,
            "days": self.days,
            "room_charge": self.room_charge,
            "gst": self.gst,
            "service_charge": self.service_charge,
            "grand_total": self.grand_total,
            "status": self.status
        }


class FileStorage:
    """Manages raw operations on bookings.txt file database."""

    def __init__(self, filename: str = BOOKINGS_FILE) -> None:
        self.filename = filename
        self.headers = [
            "booking_id", "name", "phone", "email", "room_type",
            "guests", "days", "room_charge", "gst", "service_charge",
            "grand_total", "status"
        ]

    def load_bookings(self) -> List[Booking]:
        """Loads all reservation records from bookings.txt."""
        if not os.path.exists(self.filename):
            # Create file with headers if it doesn't exist
            with open(self.filename, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=self.headers)
                writer.writeheader()
            return []

        bookings = []
        with open(self.filename, mode="r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    bookings.append(Booking.from_row(row))
                except (ValueError, KeyError):
                    # Skip corrupt rows
                    continue
        return bookings

    def save_bookings(self, bookings: List[Booking]) -> None:
        """Writes the complete bookings list back to the txt database file."""
        with open(self.filename, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=self.headers)
            writer.writeheader()
            for booking in bookings:
                writer.writerow(booking.to_row())


class StayEaseSystem:
    """Coordinates StayEase Hotel operations, inventories, and billing rules."""

    def __init__(self, bookings_filename: str = BOOKINGS_FILE) -> None:
        self.storage = FileStorage(bookings_filename)
        self.bookings = self.storage.load_bookings()

        # Seed standard rooms dictionary matching specified parameters
        self.room_types: Dict[str, RoomType] = {
            "Single": RoomType("Single", 1500, 10),
            "Double": RoomType("Double", 2500, 7),
            "Deluxe": RoomType("Deluxe", 4000, 5)
        }

        # Next booking ID counter initialization
        if self.bookings:
            self.booking_id_counter = max(b.booking_id for b in self.bookings) + 1
        else:
            self.booking_id_counter = 1001

    def get_rooms_left(self) -> Dict[str, int]:
        """Calculates current room vacancies: total capacity minus active occupancies."""
        # Active occupants have status "CONFIRMED". Completed stays release rooms.
        occupied = {name: 0 for name in self.room_types}
        for b in self.bookings:
            if b.status == "CONFIRMED" and b.room_type in occupied:
                occupied[b.room_type] += 1

        return {
            name: room.total_capacity - occupied[name]
            for name, room in self.room_types.items()
        }

    def show_rooms(self) -> None:
        """Displays available rooms and pricing."""
        rooms_left = self.get_rooms_left()
        print("\n" + "=" * 60)
        print("                 AVAILABLE ROOMS")
        print("=" * 60)
        print(f"{'Room Type':<15}{'Available':<15}{'Price/Day'}")
        print("-" * 60)
        for name, room in self.room_types.items():
            print(f"{name:<15}{rooms_left[name]:<15}₹{room.price}")
        print("=" * 60)

    def book_room(self, name: str, phone: str, email: str, room_type: str, guests: int, days: int) -> Tuple[bool, str, Optional[Booking]]:
        """Validates inventory, applies financial calculations, and stores new booking."""
        normalized_type = room_type.strip().title()
        if normalized_type not in self.room_types:
            return False, "Invalid Room Type!", None

        rooms_left = self.get_rooms_left()
        if rooms_left[normalized_type] <= 0:
            return False, "Sorry! Room Not Available.", None

        # Financial Calculations
        price = self.room_types[normalized_type].price
        room_charge = price * days
        gst = int(room_charge * 0.18)  # 18% GST rounded to integer
        service_charge = 500           # Flat rate service charge
        grand_total = room_charge + gst + service_charge

        booking = Booking(
            booking_id=self.booking_id_counter,
            name=name.strip(),
            phone=phone.strip(),
            email=email.strip(),
            room_type=normalized_type,
            guests=guests,
            days=days,
            room_charge=room_charge,
            gst=gst,
            service_charge=service_charge,
            grand_total=grand_total,
            status="CONFIRMED"
        )

        self.bookings.append(booking)
        self.storage.save_bookings(self.bookings)
        self.booking_id_counter += 1

        return True, "Booking Confirmed!", booking

    def view_bookings(self) -> List[Booking]:
        """Returns all booking history."""
        return self.bookings

    def search_booking(self, booking_id: int) -> Optional[Booking]:
        """Searches for a booking record matching the ID."""
        for b in self.bookings:
            if b.booking_id == booking_id:
                return b
        return None

    def cancel_booking(self, booking_id: int) -> Tuple[bool, str]:
        """Updates booking status to CANCELLED and restores inventory."""
        booking = self.search_booking(booking_id)
        if not booking:
            return False, "Booking Not Found!"
        
        if booking.status == "CANCELLED":
            return False, "Booking is already cancelled."

        booking.status = "CANCELLED"
        self.storage.save_bookings(self.bookings)
        return True, "Booking Cancelled Successfully!"

    def get_dashboard_metrics(self) -> dict:
        """Assembles dashboard parameters: totals, vacancies, and revenues."""
        total_bookings = len(self.bookings)
        # Confirmed bookings count = CONFIRMED + COMPLETED
        confirmed = sum(1 for b in self.bookings if b.status in ("CONFIRMED", "COMPLETED"))
        cancelled = sum(1 for b in self.bookings if b.status == "CANCELLED")

        rooms_left = self.get_rooms_left()

        # Revenue = sum of base room_charge for all CONFIRMED and COMPLETED bookings
        total_revenue = sum(b.room_charge for b in self.bookings if b.status in ("CONFIRMED", "COMPLETED"))

        return {
            "total_bookings": total_bookings,
            "confirmed_bookings": confirmed,
            "cancelled_bookings": cancelled,
            "single_left": rooms_left["Single"],
            "double_left": rooms_left["Double"],
            "deluxe_left": rooms_left["Deluxe"],
            "revenue": total_revenue
        }

    def generate_pdf_report(self) -> Tuple[bool, str]:
        """Generates a professional PDF report containing system health metrics. Fallback to text file."""
        metrics = self.get_dashboard_metrics()
        rooms_left = self.get_rooms_left()

        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib import colors

            doc = SimpleDocTemplate(REPORT_PDF_FILE, pagesize=letter)
            story = []
            styles = getSampleStyleSheet()

            # Custom styles
            title_style = ParagraphStyle(
                'ReportTitle',
                parent=styles['Heading1'],
                fontSize=24,
                leading=28,
                textColor=colors.HexColor('#2A363B'),
                alignment=1, # Center
                spaceAfter=20
            )
            section_style = ParagraphStyle(
                'SectionTitle',
                parent=styles['Heading2'],
                fontSize=14,
                leading=18,
                textColor=colors.HexColor('#99B898'),
                spaceBefore=15,
                spaceAfter=8
            )

            story.append(Paragraph("StayEase Hotel Status Report", title_style))
            story.append(Spacer(1, 10))

            # 1. Dashboard Metrics
            story.append(Paragraph("Executive Summary", section_style))
            summary_data = [
                ["Metric", "Value"],
                ["Total Bookings Logs", str(metrics["total_bookings"])],
                ["Confirmed & Completed Bookings", str(metrics["confirmed_bookings"])],
                ["Cancelled Reservations", str(metrics["cancelled_bookings"])],
                ["Total Room Revenue", f"Rs. {metrics['revenue']:,}"]
            ]
            t_summary = Table(summary_data, colWidths=[200, 200])
            t_summary.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (1, 0), colors.HexColor('#2A363B')),
                ('TEXTCOLOR', (0, 0), (1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('FONTNAME', (0, 0), (1, 0), 'Helvetica-Bold')
            ]))
            story.append(t_summary)
            story.append(Spacer(1, 15))

            # 2. Inventory Vacancies
            story.append(Paragraph("Inventory Status", section_style))
            inventory_data = [
                ["Room Type", "Rooms Remaining", "Price Per Day"],
                ["Single Room", str(metrics["single_left"]), "Rs. 1,500"],
                ["Double Room", str(metrics["double_left"]), "Rs. 2,500"],
                ["Deluxe Room", str(metrics["deluxe_left"]), "Rs. 4,000"]
            ]
            t_inventory = Table(inventory_data, colWidths=[150, 150, 100])
            t_inventory.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (2, 0), colors.HexColor('#99B898')),
                ('TEXTCOLOR', (0, 0), (2, 0), colors.HexColor('#2A363B')),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('FONTNAME', (0, 0), (2, 0), 'Helvetica-Bold')
            ]))
            story.append(t_inventory)

            doc.build(story)
            return True, f"PDF report successfully written to '{REPORT_PDF_FILE}'."

        except ImportError:
            # ReportLab not installed: Safe fallback to structured txt report
            with open(REPORT_TXT_FILE, mode="w", encoding="utf-8") as f:
                f.write("=" * 60 + "\n")
                f.write("            STAYEASE HOTEL STATUS REPORT\n")
                f.write("=" * 60 + "\n\n")
                f.write(f"Total Bookings        : {metrics['total_bookings']}\n")
                f.write(f"Confirmed Bookings    : {metrics['confirmed_bookings']}\n")
                f.write(f"Cancelled Bookings    : {metrics['cancelled_bookings']}\n\n")
                f.write(f"Single Rooms Left     : {metrics['single_left']}\n")
                f.write(f"Double Rooms Left     : {metrics['double_left']}\n")
                f.write(f"Deluxe Rooms Left     : {metrics['deluxe_left']}\n\n")
                f.write(f"Total Revenue         : Rs. {metrics['revenue']:,}\n")
                f.write("=" * 60 + "\n")
            return False, f"ReportLab is not installed. Text report written to '{REPORT_TXT_FILE}'."


# Helpers for Safe User Inputs
def get_string_input(prompt: str) -> str:
    """Safely retrieves a non-empty string from terminal."""
    while True:
        val = input(prompt).strip()
        if not val:
            print(f"{COLOR_RED}Input cannot be empty.{COLOR_RESET}")
            continue
        return val


def get_integer_input(prompt: str, min_val: int = 1) -> int:
    """Safely parses inputs into integers and validates constraints."""
    while True:
        try:
            raw = input(prompt).strip()
            val = int(raw)
            if val < min_val:
                print(f"{COLOR_RED}Value must be at least {min_val}.{COLOR_RESET}")
                continue
            return val
        except ValueError:
            print(f"{COLOR_RED}Invalid input. Please enter a whole number.{COLOR_RESET}")


def get_phone_input(prompt: str) -> str:
    """Safely prompts for a phone number."""
    while True:
        phone = get_string_input(prompt)
        digits = "".join(filter(str.isdigit, phone))
        if len(digits) < 7:
            print(f"{COLOR_RED}Invalid phone! Must contain at least 7 digits.{COLOR_RESET}")
            continue
        return phone


def get_email_input(prompt: str) -> str:
    """Retrieves an email input and does basic string validation."""
    while True:
        email = get_string_input(prompt)
        if "@" not in email or "." not in email:
            print(f"{COLOR_RED}Invalid email address format.{COLOR_RESET}")
            continue
        return email


def print_receipt(booking: Booking) -> None:
    """Prints a beautiful room booking confirmation sheet."""
    print("\n" + "=" * 60)
    print("                    STAYEASE HOTEL")
    print("=" * 60)
    print("\n                 BOOKING CONFIRMATION\n")
    print(f"Booking ID      : {booking.booking_id}")
    print(f"Customer Name   : {booking.name}")
    print(f"Phone Number    : {booking.phone}")
    print(f"Email           : {booking.email}")
    print()
    print(f"Room Type       : {booking.room_type}")
    print(f"Guests          : {booking.guests}")
    print(f"Stay Duration   : {booking.days} Days")
    print("-" * 60)
    print(f"Room Charge     : ₹{booking.room_charge}")
    print(f"GST (18%)       : ₹{booking.gst}")
    print(f"Service Charge  : ₹{booking.service_charge}")
    print("-" * 60)
    print(f"Grand Total     : ₹{booking.grand_total}")
    print("-" * 60)
    print(f"Status          : {booking.status}")
    print("=" * 60)
    print("      Thank You For Choosing StayEase Hotel")
    print("=" * 60)


def print_invoice(booking: Booking) -> None:
    """Prints a structured hotel invoice layout."""
    print("\n" + "=" * 45)
    print("             HOTEL INVOICE")
    print("=" * 45)
    print(f"Booking ID    : {booking.booking_id}")
    print(f"Customer Name : {booking.name}")
    print(f"Email         : {booking.email}")
    print(f"Room Type     : {booking.room_type}")
    print(f"Days          : {booking.days}")
    print("-" * 45)
    print(f"Base Amount   : ₹{booking.room_charge}")
    print(f"GST (18%)     : ₹{booking.gst}")
    print(f"Svc Charge    : ₹{booking.service_charge}")
    print("-" * 45)
    print(f"{COLOR_BOLD}Total Amount  : ₹{booking.grand_total}{COLOR_RESET}")
    print("=" * 45)


def print_dashboard(metrics: dict) -> None:
    """Displays the administrative dashboard metrics."""
    print("\n" + "=" * 60)
    print("                    HOTEL DASHBOARD")
    print("=" * 60)
    print(f"Total Bookings        : {metrics['total_bookings']}")
    print(f"Confirmed Bookings    : {metrics['confirmed_bookings']}")
    print(f"Cancelled Bookings    : {metrics['cancelled_bookings']}")
    print()
    print(f"Single Rooms Left     : {metrics['single_left']}")
    print(f"Double Rooms Left     : {metrics['double_left']}")
    print(f"Deluxe Rooms Left     : {metrics['deluxe_left']}")
    print()
    print(f"Total Revenue         : ₹{metrics['revenue']:,}")
    print("=" * 60)


def main() -> None:
    """Main program execution loop."""
    system = StayEaseSystem()

    while True:
        print("\n" + "=" * 50)
        print("          STAYEASE HOTEL RESERVATION")
        print("=" * 50)
        print("1. Show Available Rooms")
        print("2. Book Room")
        print("3. View All Bookings")
        print("4. Search Booking")
        print("5. Generate Bill / Invoice")
        print("6. Cancel Booking")
        print("7. View Hotel Dashboard")
        print("8. Generate Status Report (PDF/Text)")
        print("9. Exit")
        print("=" * 50)

        choice = input("Enter Your Choice : ").strip()

        if choice == "1":
            system.show_rooms()

        elif choice == "2":
            system.show_rooms()
            print("\nEnter Customer Details")
            print("-" * 30)
            name = get_string_input("Customer Name : ")
            phone = get_phone_input("Phone Number  : ")
            email = get_email_input("Email Address : ")
            guests = get_integer_input("No. of Guests : ")
            room_type = get_string_input("Room Type (Single/Double/Deluxe): ")
            days = get_integer_input("Number of Days : ")

            success, message, booking = system.book_room(
                name=name, phone=phone, email=email, room_type=room_type, guests=guests, days=days
            )

            if success and booking:
                print(f"\n{COLOR_GREEN}✔ {message}{COLOR_RESET}")
                print_receipt(booking)
            else:
                print(f"\n{COLOR_RED}✘ {message}{COLOR_RESET}")

        elif choice == "3":
            bookings = system.view_bookings()
            if not bookings:
                print(f"\n{COLOR_YELLOW}No Bookings Found!{COLOR_RESET}")
                continue

            print("\n" + "=" * 110)
            print("                                            ALL BOOKINGS")
            print("=" * 110)
            print(f"{'ID':<6}{'Customer':<18}{'Phone':<14}{'Room Type':<12}{'Guests':<8}{'Days':<6}{'Total Bill':<12}{'Status'}")
            print("-" * 110)
            for b in bookings:
                print(
                    f"{b.booking_id:<6}"
                    f"{b.name[:16]:<18}"
                    f"{b.phone:<14}"
                    f"{b.room_type:<12}"
                    f"{b.guests:<8}"
                    f"{b.days:<6}"
                    f"₹{b.grand_total:<11}"
                    f"{b.status}"
                )
            print("=" * 110)

        elif choice == "4":
            b_id = get_integer_input("\nEnter Booking ID : ")
            booking = system.search_booking(b_id)
            if booking:
                print(f"\n{COLOR_GREEN}✔ Booking Found{COLOR_RESET}")
                print_receipt(booking)
            else:
                print(f"\n{COLOR_RED}✘ Booking Not Found!{COLOR_RESET}")

        elif choice == "5":
            b_id = get_integer_input("\nEnter Booking ID : ")
            booking = system.search_booking(b_id)
            if booking:
                print_invoice(booking)
            else:
                print(f"\n{COLOR_RED}✘ Booking Not Found!{COLOR_RESET}")

        elif choice == "6":
            b_id = get_integer_input("\nEnter Booking ID to Cancel : ")
            success, message = system.cancel_booking(b_id)
            if success:
                print(f"\n{COLOR_GREEN}✔ {message}{COLOR_RESET}")
            else:
                print(f"\n{COLOR_RED}✘ {message}{COLOR_RESET}")

        elif choice == "7":
            metrics = system.get_dashboard_metrics()
            print_dashboard(metrics)

        elif choice == "8":
            success, message = system.generate_pdf_report()
            if success:
                print(f"\n{COLOR_GREEN}✔ {message}{COLOR_RESET}")
            else:
                print(f"\n{COLOR_YELLOW}⚠ {message}{COLOR_RESET}")

        elif choice == "9":
            print("\n" + "=" * 50)
            print("Thank You For Using")
            print("STAYEASE HOTEL RESERVATION SYSTEM")
            print("Visit Again!")
            print("=" * 50 + "\n")
            sys.exit(0)

        else:
            print(f"\n{COLOR_RED}Invalid Choice! Please Try Again.{COLOR_RESET}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nApplication terminated. Goodbye!")
        sys.exit(0)
