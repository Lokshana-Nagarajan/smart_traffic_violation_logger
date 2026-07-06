from flask import Flask, render_template, request, redirect
from models import db, Violation
import qrcode
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///traffic.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

# Home
@app.route('/')
def index():
    return render_template('index.html')

# Add violation
@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        v = Violation(
            vehicle_no=request.form['vehicle'],
            violation_type=request.form['type'],
            location=request.form['location'],
            fine=request.form['fine']
        )
        db.session.add(v)
        db.session.commit()

        # QR generation
        qr_data = f"http://127.0.0.1:5000/status/{v.id}"
        img = qrcode.make(qr_data)

        path = f"static/qr_codes/{v.id}.png"
        img.save(path)

        v.qr_code = path
        db.session.commit()

        return redirect('/history')

    return render_template('add.html')

# History + filters
@app.route('/history')
def history():
    vehicle = request.args.get('vehicle')
    status = request.args.get('status')
    vtype = request.args.get('type')

    query = Violation.query

    if vehicle:
        query = query.filter(Violation.vehicle_no.contains(vehicle))
    if status:
        query = query.filter_by(status=status)
    if vtype:
        query = query.filter(Violation.violation_type.contains(vtype))

    data = query.all()
    return render_template('history.html', data=data)

# Mark paid
@app.route('/pay/<int:id>')
def pay(id):
    r = Violation.query.get(id)
    r.status = "Paid"
    db.session.commit()
    return redirect('/history')

# Public status (QR)
@app.route('/status/<int:id>')
def status(id):
    r = Violation.query.get(id)
    return render_template('status.html', r=r)

# Challan page
@app.route('/challan/<int:id>')
def challan(id):
    r = Violation.query.get(id)
    return render_template('challan.html', r=r)

if __name__ == '__main__':
    app.run(debug=True)