import os
from flask import Flask, render_template_string, request, redirect, session, send_file
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "mi-negocio-secreto-2026-xyz")

ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "idealrefrigeria.ventas@gmail.com")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "Negocio2026")
NOMBRE_NEGOCIO = os.environ.get("NOMBRE_NEGOCIO", "Ideal Refrigeracion")

presupuestos = []

HTML_LOGIN = """
<h2 style="font-family:sans-serif;text-align:center;margin-top:50px">{{negocio}} - Ingresar</h2>
<form method="post" style="max-width:300px;margin:auto;display:flex;flex-direction:column;gap:10px">
<input name="email" placeholder="Email" required style="padding:12px">
<input name="password" type="password" placeholder="Contraseña" required style="padding:12px">
<button style="padding:12px;background:#16a34a;color:white;border:none;border-radius:8px">Entrar</button>
</form>
"""

HTML_HOME = """
<h2 style="font-family:sans-serif;text-align:center">{{negocio}} - Nuevo Presupuesto</h2>
<form method="post" action="/crear" style="max-width:400px;margin:auto;display:flex;flex-direction:column;gap:10px">
<input name="cliente" placeholder="Nombre del cliente" required style="padding:12px">
<input name="telefono" placeholder="Teléfono" style="padding:12px">
<input name="equipo" placeholder="Ej: Aire 3000 frigorias" required style="padding:12px">
<input name="precio" placeholder="Precio $" required type="number" style="padding:12px">
<textarea name="detalle" placeholder="Detalle del trabajo" style="padding:12px"></textarea>
<button style="padding:12px;background:#16a34a;color:white;border:none;border-radius:8px">Crear Presupuesto y Descargar PDF</button>
</form>
<p style="text-align:center"><a href="/logout">Salir</a></p>
"""

@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        if request.form.get("email") == ADMIN_EMAIL and request.form.get("password") == ADMIN_PASSWORD:
            session["user"] = True
            return redirect("/panel")
        return "Email o contraseña incorrectos <a href='/'>Volver</a>"
    return render_template_string(HTML_LOGIN, negocio=NOMBRE_NEGOCIO)

@app.route("/panel")
def panel():
    if not session.get("user"):
        return redirect("/")
    return render_template_string(HTML_HOME, negocio=NOMBRE_NEGOCIO)

@app.route("/crear", methods=["POST"])
def crear():
    if not session.get("user"):
        return redirect("/")
    cliente = request.form.get("cliente")
    telefono = request.form.get("telefono")
    equipo = request.form.get("equipo")
    precio = request.form.get("precio")
    detalle = request.form.get("detalle")
    presupuestos.append({"cliente": cliente, "equipo": equipo, "precio": precio})

    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    p.setFont("Helvetica-Bold", 20)
    p.drawString(50, 800, NOMBRE_NEGOCIO)
    p.setFont("Helvetica", 12)
    p.drawString(50, 770, f"Cliente: {cliente}")
    p.drawString(50, 750, f"Telefono: {telefono}")
    p.drawString(50, 730, f"Equipo: {equipo}")
    p.drawString(50, 710, f"Detalle: {detalle}")
    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, 680, f"Total: ${precio}")
    p.showPage()
    p.save()
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name=f"presupuesto-{cliente}.pdf", mimetype="application/pdf")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
