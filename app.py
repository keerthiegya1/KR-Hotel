# app.py
import urllib.parse
from flask import Flask, render_template, request, redirect, url_for, flash
import os
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import and_
from sqlalchemy.orm import joinedload # Import joinedload for eager loading

# Initialize SQLAlchemy
db = SQLAlchemy()

# Define models (formerly in models1.py - now defined directly here for the combined file)
class Room(db.Model):
    __tablename__ = 'room' # Explicitly set table name to match SQL script if different from model name
    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.String(10), unique=True, nullable=False)
    type = db.Column(db.String(50), nullable=False)
    price = db.Column(db.Float, nullable=False)
    is_available = db.Column(db.Boolean, default=True)
    bookings = db.relationship('Booking', backref='room', lazy=True)

class Booking(db.Model):
    __tablename__ = 'bookings' # Explicitly set table name to match SQL script if different from model name
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(100), nullable=False)
    customer_email = db.Column(db.String(120), nullable=True)
    customer_phone = db.Column(db.String(20), nullable=True)
    room_id = db.Column(db.Integer, db.ForeignKey('room.id')) # Ensure 'room.id' matches the actual table name
    check_in = db.Column(db.String(20))
    check_out = db.Column(db.String(20))
    num_persons = db.Column(db.Integer)
    is_paid = db.Column(db.Boolean, default=False)
    status = db.Column(db.String(50), default='pending')


app = Flask(__name__)

# --- MySQL Connection String ---
# 1. URL-encode your password
mysql_password = urllib.parse.quote_plus(
    os.environ.get('MYSQL_PASSWORD', '')
)

app.config['SQLALCHEMY_DATABASE_URI'] = (
    f'mysql+pymysql://root:{mysql_password}@localhost/hotel_booking_db'
)
# -----------------------------

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'a_very_secret_key_for_your_app' # IMPORTANT: Change this to a strong, random key in production!

db.init_app(app)

@app.route('/')
def home():
    """
    Renders the main home page (home.html) and includes database status.
    """
    db_status_message = ""
    with app.app_context(): # Ensure we are in an application context for DB operations
        try:
            # Check database connection and room count
            count = Room.query.count()
            db_status_message = f"✅ Database works. Room count: {count}"
        except Exception as e:
            db_status_message = f"❌ DB error: {e}"

    return render_template('home.html', db_status=db_status_message)

@app.route('/check_dates', methods=['GET'])
def check_dates_page():
    """Renders the dedicated page for checking availability dates."""
    with app.app_context(): # Ensure we are in an application context for DB operations
        # Fetch distinct room types to populate the 'Rooms' dropdown
        room_types = db.session.query(Room.type).distinct().all()
        room_types = [r[0] for r in room_types] # Extract string from tuple
    return render_template('check_dates.html', room_types=room_types)

@app.route('/rooms', methods=['GET'])
def rooms_list():
    """Renders the rooms listing page (index1.html), now with optional filtering."""
    check_in = request.args.get('check_in')
    check_out = request.args.get('check_out')
    num_adults = request.args.get('adults', type=int)
    num_children = request.args.get('children', type=int)
    room_type_filter = request.args.get('room_type')

    with app.app_context(): # Ensure we are in an application context for DB operations
        rooms_query = Room.query.filter_by(is_available=True)

        # Calculate num_persons if adults or children are provided
        num_persons = 0
        if num_adults is not None:
            num_persons += num_adults
        if num_children is not None:
            num_persons += num_children

        # Apply filtering based on num_persons only if at least one person is specified
        if num_persons > 0:
            if num_persons == 1:
                rooms_query = rooms_query.filter(Room.type == 'Single')
            elif num_persons == 2:
                rooms_query = rooms_query.filter(Room.type == 'Double')
            # For 3 or 4 persons, assuming Suite or Twin
            elif num_persons > 2 and num_persons < 5:
                rooms_query = rooms_query.filter(Room.type.in_(['Suite', 'Twin']))
            elif num_persons >= 5: # Changed condition to >= 5 for Penthouse
                rooms_query = rooms_query.filter(Room.type == 'Penthouse')

        if room_type_filter and room_type_filter != 'any':
            rooms_query = rooms_query.filter_by(type=room_type_filter)

        rooms = rooms_query.all()

    return render_template('index1.html', rooms=rooms,
                           check_in=check_in, check_out=check_out,
                           num_adults=num_adults, num_children=num_children, room_type_filter=room_type_filter)

@app.route('/book/<int:room_id>', methods=['GET', 'POST'])
def book_room1(room_id):
    with app.app_context(): # Ensure we are in an application context for DB operations
        room = Room.query.get_or_404(room_id)

        # Retrieve values from query parameters (GET request from index1.html)
        check_in_str = request.args.get('check_in')
        check_out_str = request.args.get('check_out')
        num_adults = request.args.get('adults', type=int)
        num_children = request.args.get('children', type=int)

        if request.method == 'POST':
            # Retrieve values from form submission (POST request from book_room1.html)
            customer_name = request.form.get('customer_name')
            customer_email = request.form.get('customer_email')
            customer_phone = request.form.get('customer_phone')
            form_check_in = request.form.get('check_in')
            form_check_out = request.form.get('check_out')
            form_num_adults = request.form.get('adults', type=int)
            form_num_children = request.form.get('children', type=int)

            # Basic validation
            if not all([customer_name, customer_email, form_check_in, form_check_out, form_num_adults is not None, form_num_children is not None]):
                flash("Please fill in all required booking details.", "error")
                # Redirect back, passing the filled data to pre-fill the form again
                return redirect(url_for('book_room1', room_id=room.id,
                                        check_in=form_check_in, check_out=form_check_out,
                                        adults=form_num_adults, children=form_num_children))

            num_persons = form_num_adults + form_num_children # Correct calculation here

            try:
                booking = Booking(
                    customer_name=customer_name,
                    customer_email=customer_email,
                    customer_phone=customer_phone,
                    room_id=room.id,
                    check_in=form_check_in,
                    check_out=form_check_out,
                    num_persons=num_persons
                )
                db.session.add(booking)
                db.session.commit()
                flash("Booking successful! Proceed to payment.", "success")
                return redirect(url_for('payment1', booking_id=booking.id))
            except Exception as e:
                db.session.rollback()
                flash(f"Error creating booking: {e}", "error")
                # Redirect back on error, passing the data to pre-fill the form
                return redirect(url_for('book_room1', room_id=room.id,
                                        check_in=form_check_in, check_out=form_check_out,
                                        adults=form_num_adults, children=form_num_children))

        # For GET request (initial page load or redirect from error),
        # render the form with pre-filled data if available from query parameters
        return render_template('book_room1.html', room=room,
                               check_in=check_in_str, check_out=check_out_str,
                               adults=num_adults, children=num_children)

@app.route('/payment1/<int:booking_id>', methods=['GET', 'POST'])
def payment1(booking_id):
    with app.app_context(): # Ensure we are in an application context for DB operations
        # Eager load the 'room' relationship to avoid DetachedInstanceError
        booking = Booking.query.options(joinedload(Booking.room)).get_or_404(booking_id)
        if request.method == 'POST':
            booking.is_paid = True
            booking.status = 'ongoing'
            db.session.commit()
            flash("Payment successful! Your booking is confirmed.", "success")
            return redirect(url_for('bookings'))
    return render_template('payment1.html', booking=booking)

@app.route('/bookings')
def bookings():
    with app.app_context():
        latest_booking = Booking.query.options(
            joinedload(Booking.room)
        ).order_by(Booking.id.desc()).first()

    return render_template('bookings.html', bookings=[latest_booking] if latest_booking else [])
# --- NEW ROUTE FOR HOTEL INFO PAGE ---
@app.route('/info')
def hotel_info():
    """
    Renders the hotel information page (info.html).
    This route is necessary for the 'Info' link in home.html to work.
    """
    return render_template('info.html')
# -------------------------------------

if __name__ == '__main__':
    with app.app_context():
        # IMPORTANT: Remove or comment out db.create_all() and data population
        # if you are managing schema and initial data directly via MySQL script.
        # This prevents duplicate table creation and data insertion.
        # db.create_all()
        # Room.query.delete()
        # db.session.commit()
        # ... (sample_rooms data insertion code) ...

        

        print("Flask app starting. Database connection will be via MySQL.")


    app.run(debug=True, use_reloader=False) # use_reloader=False prevents running the app twice
