from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'mysecretkey'

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# -------------------
# DATABASE TABLES
# -------------------

class Bus(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    bus_number = db.Column(db.String(50), nullable=False)
    driver_name = db.Column(db.String(100), nullable=False)


class Route(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    start_point = db.Column(db.String(100), nullable=False)
    end_point = db.Column(db.String(100), nullable=False)


class Location(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    bus_id = db.Column(db.Integer, nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)


# -------------------
# HOME PAGE
# -------------------

@app.route('/')
def home():
    if 'admin' not in session:
        return redirect('/login')

    return render_template('dashboard.html')


# -------------------
# LOGIN
# -------------------

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == 'admin' and password == '1234':
            session['admin'] = True
            return redirect('/')

    return render_template('login.html')


# -------------------
# LOGOUT
# -------------------

@app.route('/logout')
def logout():
    session.pop('admin', None)
    return redirect('/login')


# -------------------
# ADD BUS
# -------------------

@app.route('/add_bus', methods=['GET', 'POST'])
def add_bus():
    if 'admin' not in session:
        return redirect('/login')

    if request.method == 'POST':
        bus_number = request.form['bus_number']
        driver_name = request.form['driver_name']

        new_bus = Bus(
            bus_number=bus_number,
            driver_name=driver_name
        )

        db.session.add(new_bus)
        db.session.commit()

        return redirect('/add_bus')

    return render_template('add_bus.html')


# -------------------
# VIEW BUSES
# -------------------

@app.route('/view_buses')
def view_buses():
    if 'admin' not in session:
        return redirect('/login')

    buses = Bus.query.all()
    return render_template('view_buses.html', buses=buses)


# -------------------
# UPDATE LOCATION
# -------------------

@app.route('/update_location', methods=['GET', 'POST'])
def update_location():
    if 'admin' not in session:
        return redirect('/login')

    if request.method == 'POST':
        bus_id = request.form['bus_id']
        latitude = request.form['latitude']
        longitude = request.form['longitude']

        new_location = Location(
            bus_id=bus_id,
            latitude=latitude,
            longitude=longitude
        )

        db.session.add(new_location)
        db.session.commit()

        return redirect('/update_location')

    return render_template('update_location.html')


# -------------------
# TRACK BUS
# -------------------

@app.route('/track_bus/<int:bus_id>')
def track_bus(bus_id):
    if 'admin' not in session:
        return redirect('/login')

    latest_location = Location.query.filter_by(bus_id=bus_id)\
        .order_by(Location.updated_at.desc()).first()

    return render_template(
        'track_bus.html',
        location=latest_location,
        bus_id=bus_id
    )


# -------------------
# CREATE DATABASE
# -------------------

with app.app_context():
    db.create_all()


# -------------------
# RUN APP
# -------------------

if __name__ == '__main__':
    app.run(debug=True)