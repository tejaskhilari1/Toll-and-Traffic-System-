from flask import Flask, render_template, request, jsonify
import sqlite3
import qrcode
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

app = Flask(__name__)

# Toll rates
toll_rates = {
    "car": 50,
    "bike": 20,
    "truck": 100
}

traffic_light = "RED"

# Database init
def init_db():
    conn = sqlite3.connect('toll.db')
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    vehicle_number TEXT,
                    vehicle_type TEXT,
                    amount INTEGER
                )''')

    conn.commit()
    conn.close()

init_db()

# Home
@app.route("/")
def home():
    return render_template("index.html")

# Success page
@app.route("/success")
def success():
    return render_template("success.html")

# Traffic control
@app.route("/traffic", methods=["GET", "POST"])
def traffic():
    global traffic_light

    if request.method == "POST":
        traffic_light = request.json.get("signal")

    return jsonify({"signal": traffic_light})

# Pay toll
@app.route("/pay_toll", methods=["POST"])
def pay_toll():
    data = request.json

    vehicle = data.get("vehicle")
    number = data.get("number")

    amount = toll_rates.get(vehicle, 0)

    conn = sqlite3.connect('toll.db')
    c = conn.cursor()

    c.execute("INSERT INTO transactions (vehicle_number, vehicle_type, amount) VALUES (?, ?, ?)",
              (number, vehicle, amount))

    conn.commit()
    conn.close()

    return jsonify({"amount": amount})

# QR Code
@app.route("/generate_qr/<amount>")
def generate_qr(amount):
    img = qrcode.make(f"Pay ₹{amount} to Toll System")
    path = "static/qr.png"
    img.save(path)
    return jsonify({"qr": "/static/qr.png"})

# Receipt PDF
@app.route("/receipt/<vehicle>/<amount>")
def receipt(vehicle, amount):
    file_path = "static/receipt.pdf"

    doc = SimpleDocTemplate(file_path)
    styles = getSampleStyleSheet()

    content = []
    content.append(Paragraph("Toll Receipt", styles["Title"]))
    content.append(Paragraph(f"Vehicle: {vehicle}", styles["Normal"]))
    content.append(Paragraph(f"Amount Paid: ₹{amount}", styles["Normal"]))

    doc.build(content)

    return jsonify({"receipt": "/static/receipt.pdf"})

# Admin panel
@app.route("/admin")
def admin():
    conn = sqlite3.connect('toll.db')
    c = conn.cursor()

    c.execute("SELECT * FROM transactions")
    data = c.fetchall()

    conn.close()

    return render_template("admin.html", data=data)

if __name__ == "__main__":
    app.run(debug=True)