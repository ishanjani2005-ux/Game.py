import random, sqlite3
from flask import Flask, render_template_string, request, redirect

app = Flask(__name__)

def init_db():
    with sqlite3.connect("ishan.db") as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, text TEXT)")

init_db()
game_data = {"secret": random.randint(1, 50), "attempts": 0}

NAV = """
<div style="background:#2c3e50; padding:10px; border-radius:8px; margin-bottom:15px;">
    <a href="/" style="color:white; margin:8px; text-decoration:none; font-weight:bold;">🏠 પરિચય</a>
    <a href="/game" style="color:#f1c40f; margin:8px; text-decoration:none; font-weight:bold;">🔢 નંબર ગેમ</a>
    <a href="/rps" style="color:#1abc9c; margin:8px; text-decoration:none; font-weight:bold;">✂️ પથ્થર-કાગળ</a>
    <a href="/calc" style="color:#e67e22; margin:8px; text-decoration:none; font-weight:bold;">🧮 કેલ્ક્યુલેટર</a>
</div>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    with sqlite3.connect("ishan.db") as conn:
        if request.method == "POST":
            conn.execute("INSERT INTO messages (name, text) VALUES (?, ?)", (request.form["name"], request.form["text"]))
        msgs = conn.execute("SELECT * FROM messages ORDER BY id DESC").fetchall()
    return render_template_string(f"""
    <html><head><meta name="viewport" content="width=device-width, initial-scale=1"></head>
    <body style="font-family:sans-serif; background:#eef2f3; text-align:center; padding:15px;">
    <div style="background:white; max-width:420px; margin:auto; padding:20px; border-radius:12px;">
        {NAV}
        <h2 style="color:#d35400;">🙏 રામ રામ! હું ઈશાન જાની</h2>
        <p>ગામ: વડોદર | કોલેજ: ધોરાજી (B.A. Sem 1)</p>
        <form method="POST">
            <input name="name" placeholder="તમારું નામ" required style="width:90%; padding:8px; margin:5px;"><br>
            <textarea name="text" placeholder="સંદેશ લખો..." required style="width:90%; padding:8px; margin:5px;"></textarea><br>
            <button style="background:#27ae60; color:white; border:none; padding:10px 20px; border-radius:5px;">સેવ કરો</button>
        </form>
        <div style="text-align:left; margin-top:15px;">
            <h4>મેસેજ ({{{{ msgs|length }}}}):</h4>
            {{% for m in msgs %}}
                <p style="border-bottom:1px solid #ddd; padding:5px;">
                    <b>{{{{ m[1] }}}}:</b> {{{{ m[2] }}}} 
                    <a href="/del/{{{{ m[0] }}}}" style="color:red; float:right; text-decoration:none;">[ડિલીટ]</a>
                </p>
            {{% endfor %}}
        </div>
    </div></body></html>
    """, msgs=msgs)

@app.route("/del/<int:id>")
def delete(id):
    with sqlite3.connect("ishan.db") as conn:
        conn.execute("DELETE FROM messages WHERE id=?", (id,))
    return redirect("/")

@app.route("/game", methods=["GET", "POST"])
def game():
    msg = ""
    if request.method == "POST":
        g = int(request.form["guess"])
        game_data["attempts"] += 1
        if g < game_data["secret"]: msg = "📉 મોટો નંબર વિચાર!"
        elif g > game_data["secret"]: msg = "📈 નાનો નંબર વિચાર!"
        else:
            msg = f"🎉 સાચો નંબર {g} હતો! નવી ગેમ શરૂ!"
            game_data["secret"], game_data["attempts"] = random.randint(1, 50), 0
    return render_template_string(f"""
    <html><head><meta name="viewport" content="width=device-width, initial-scale=1"></head>
    <body style="font-family:sans-serif; background:#2c3e50; color:white; text-align:center; padding:15px;">
    <div style="background:#34495e; max-width:420px; margin:auto; padding:20px; border-radius:12px;">
        {NAV}
        <h2>🔢 નંબર ગેમ (1 થી 50)</h2>
        <form method="POST">
            <input type="number" name="guess" required style="padding:10px; width:70%;"><br><br>
            <button style="background:#e67e22; color:white; border:none; padding:10px 20px; border-radius:5px;">ચેક કરો</button>
        </form>
        <h3>{{{{ msg }}}}</h3><p>પ્રયત્નો: {{{{ att }}}}</p>
    </div></body></html>
    """, msg=msg, att=game_data["attempts"])

@app.route("/rps", methods=["GET", "POST"])
def rps():
    res = ""
    if request.method == "POST":
        u = request.form["c"]
        c = random.choice(["પથ્થર", "કાગળ", "કાતર"])
        if u == c: res = f"તમે: {u} | કમ્પ્યુટર: {c} 👉 ટાઈ!"
        elif (u=="પથ્થર" and c=="કાતર") or (u=="કાગળ" and c=="પથ્થર") or (u=="કાતર" and c=="કાગળ"): res = f"તમે: {u} | કમ્પ્યુટર: {c} 👉 🎉 તમે જીત્યા!"
        else: res = f"તમે: {u} | કમ્પ્યુટર: {c} 👉 😅 કમ્પ્યુટર જીત્યું!"
    return render_template_string(f"""
    <html><head><meta name="viewport" content="width=device-width, initial-scale=1"></head>
    <body style="font-family:sans-serif; background:#16a085; color:white; text-align:center; padding:15px;">
    <div style="background:#1abc9c; max-width:420px; margin:auto; padding:20px; border-radius:12px;">
        {NAV}
        <h2>✂️ પથ્થર-કાગળ-કાતર</h2>
        <form method="POST">
            <button name="c" value="પથ્થર" style="padding:10px;">🪨 પથ્થર</button>
            <button name="c" value="કાગળ" style="padding:10px;">📄 કાગળ</button>
            <button name="c" value="કાતર" style="padding:10px;">✂️ કાતર</button>
        </form>
        <h3>{{{{ res }}}}</h3>
    </div></body></html>
    """, res=res)

@app.route("/calc", methods=["GET", "POST"])
def calc():
    ans = ""
    if request.method == "POST":
        n1, n2, op = float(request.form["n1"]), float(request.form["n2"]), request.form["op"]
        if op == "+": ans = n1 + n2
        elif op == "-": ans = n1 - n2
        elif op == "*": ans = n1 * n2
        elif op == "/": ans = round(n1 / n2, 2) if n2 != 0 else "0 વડે ન ભગાય"
    return render_template_string(f"""
    <html><head><meta name="viewport" content="width=device-width, initial-scale=1"></head>
    <body style="font-family:sans-serif; background:#eef2f3; text-align:center; padding:15px;">
    <div style="background:white; max-width:420px; margin:auto; padding:20px; border-radius:12px;">
        {NAV}
        <h2>🧮 કેલ્ક્યુલેટર</h2>
        <form method="POST">
            <input type="number" step="any" name="n1" placeholder="નંબર 1" required style="padding:8px; width:80%; margin:5px;"><br>
            <select name="op" style="padding:8px; width:85%;"><option value="+">+</option><option value="-">-</option><option value="*">*</option><option value="/">/</option></select><br>
            <input type="number" step="any" name="n2" placeholder="નંબર 2" required style="padding:8px; width:80%; margin:5px;"><br>
            <button style="background:#d35400; color:white; border:none; padding:10px 20px; border-radius:5px;">ગણતરી કરો</button>
        </form>
        <h3 style="color:green;">જવાબ: {{{{ ans }}}}</h3>
    </div></body></html>
    """, ans=ans)

if __name__ == "__main__":
    app.run(debug=True)
