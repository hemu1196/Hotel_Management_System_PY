import os
import unittest
from hotel_management import StayEaseSystem, Booking


class TestStayEaseSystem(unittest.TestCase):
    """Unit tests for the StayEase Hotel Reservation System logic and calculations."""

    def setUp(self) -> None:
        # Use a temporary file for tests to isolate from actual data
        self.test_db = "test_bookings_db.txt"
        self.system = StayEaseSystem(bookings_filename=self.test_db)

    def tearDown(self) -> None:
        # Clean up database text file after each test
        if os.path.exists(self.test_db):
            os.remove(self.test_db)

    def test_room_initialization_prices(self) -> None:
        """Verify standard room pricing constraints."""
        self.assertEqual(self.system.room_types["Single"].price, 1500)
        self.assertEqual(self.system.room_types["Double"].price, 2500)
        self.assertEqual(self.system.room_types["Deluxe"].price, 4000)

    def test_booking_calculations_and_success(self) -> None:
        """Assert calculations for room charge, GST, service charge, and grand total."""
        success, message, booking = self.system.book_room(
            name="Hemachandra",
            phone="8309305811",
            email="hem@gmail.com",
            room_type="Deluxe",
            guests=2,
            days=3
        )

        self.assertTrue(success)
        self.assertEqual(message, "Booking Confirmed!")
        self.assertIsNotNone(booking)
        
        # Verify pricing logic
        self.assertEqual(booking.room_charge, 12000)  # 3 days * 4000
        self.assertEqual(booking.gst, 2160)          # 18% of 12000
        self.assertEqual(booking.service_charge, 500)  # Flat ₹500
        self.assertEqual(booking.grand_total, 14660)   # 12000 + 2160 + 500
        self.assertEqual(booking.status, "CONFIRMED")

    def test_booking_overcapacity(self) -> None:
        """Verify that booking a room type with zero availability fails gracefully."""
        # Deluxe has capacity of 5 rooms
        for i in range(5):
            success, _, _ = self.system.book_room("Guest", "12345", "g@g.com", "Deluxe", 1, 1)
            self.assertTrue(success)

        # 6th Deluxe booking attempt should fail
        success, message, booking = self.system.book_room("Guest 6", "12345", "g@g.com", "Deluxe", 1, 1)
        self.assertFalse(success)
        self.assertEqual(message, "Sorry! Room Not Available.")
        self.assertIsNone(booking)

    def test_cancel_booking(self) -> None:
        """Verify reservation cancellation frees up room capacity."""
        # Initial Deluxe rooms vacant: 5
        self.assertEqual(self.system.get_rooms_left()["Deluxe"], 5)

        success, _, booking = self.system.book_room("Guest", "12345", "g@g.com", "Deluxe", 1, 1)
        self.assertTrue(success)
        self.assertEqual(self.system.get_rooms_left()["Deluxe"], 4)

        # Cancel
        cancel_success, cancel_msg = self.system.cancel_booking(booking.booking_id)
        self.assertTrue(cancel_success)
        self.assertEqual(cancel_msg, "Booking Cancelled Successfully!")

        # Verify capacity restored
        self.assertEqual(self.system.get_rooms_left()["Deluxe"], 5)
        self.assertEqual(booking.status, "CANCELLED")

    def test_dashboard_metrics(self) -> None:
        """Verify dashboard statistics computation."""
        # Book a Single room (price 1500) for 2 days = room charge 3000
        self.system.book_room("Guest A", "123", "a@g.com", "Single", 1, 2)
        # Book a Double room (price 2500) for 1 day = room charge 2500
        self.system.book_room("Guest B", "456", "b@g.com", "Double", 2, 1)
        
        metrics = self.system.get_dashboard_metrics()
        self.assertEqual(metrics["total_bookings"], 2)
        self.assertEqual(metrics["confirmed_bookings"], 2)
        self.assertEqual(metrics["cancelled_bookings"], 0)
        self.assertEqual(metrics["revenue"], 5500)  # 3000 + 2500


if __name__ == "__main__":
    unittest.main()
