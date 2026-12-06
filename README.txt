CINEBOOK - MOVIE TICKET BOOKING SYSTEM
======================================

A Flask + SQLite project based on the structure of the supplied Loan Repayment Tracking System.

FEATURES
- Movie catalogue with movie details
- Show listings by theatre, date and time
- Interactive seat selection (A1-F10)
- Maximum 10 seats per booking
- Automatic ticket total calculation (demo price: Rs. 180 per ticket)
- Seat availability validation to prevent double booking
- Booking confirmation with booking ID
- Booking history
- SQLite database created automatically

REQUIREMENTS
- Python 3.9+
- Flask (install using requirements.txt)

RUN ON WINDOWS
1. Extract this ZIP file.
2. Open the extracted Movie_Ticket_Booking_System folder.
3. Double-click run_windows.bat.
4. Open http://127.0.0.1:5000 in your browser.

RUN ON MAC / LINUX
1. Extract the ZIP file and open a terminal in the project folder.
2. Run: chmod +x run_mac_linux.sh
3. Run: ./run_mac_linux.sh
4. Open http://127.0.0.1:5000 in your browser.

MANUAL RUN
python -m venv venv
Activate the virtual environment:
  Windows: venv\Scripts\activate
  Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
python app.py

NOTES
- Sample movie data and showtimes are inserted on first run.
- Sample showtimes are created for the current date.
- Ticket price is configured in app.py as TICKET_PRICE.
- Bookings are stored in movie_booking.db.
- This is an educational/demo project. It does not connect to real theatres,
  live inventory, payment gateways, SMS or email services.
- Change app.secret_key before deploying publicly.
