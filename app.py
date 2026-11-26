import random
import sqlite3
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)

# ગ્લોબલ ગેમ સ્ટેટ
game_state = {
    "secret_number": random.randint(1, 10),
    "attempts": 0,
    "message": "મેં મનમાં નવો ૧ થી ૧૦ વચ્ચે એક આંકડો ધારી લીધો છે. બોલો કયો હશે? 🤔"
}

# ડેટાબેઝ સેટઅપ (અહીં AUTOINCREMENT નો સ્પેલિંગ સાચો કરી દીધો છે)
def init_db():
    conn = sqlite3.connect('desi_khata.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS friends (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# --- HTML ટેમ્પલેટ ---
FRIENDS_HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>મિત્રોની ડાયરી અને ગેમ</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body>
    <h2>🎮 નંબર ગેસિંગ ગેમ</h2>
    <p>{{ game_message }}</p>
    <form action="/game/guess" method="POST">
        <input type="number" name="guess" placeholder="આંકડો લખો (૧ થી ૧૦)" required>
        <button type="submit">ધારો!</button>
    </form>
    <br>
    <a href="/game/reset"><button>ગેમ રિસેટ કરો 🔄</button></a>

    <hr>

    <h2>📖 કોલેજના મિત્રોની ડાયરી</h2>
    <form action="/friends/add" method="POST">
        <input type="text" name="friend_name" placeholder="મિત્રનું નામ" required>
        <input type="text" name="friend_phone" placeholder="મોબાઈલ નંબર" required>
        <button type="submit">ઉમેરો ➕</button>
    </form>

    <h3>તમારા મિત્રોનું લિસ્ટ:</h3>
    <ul>
        {% for friend in friends %}
            <li><strong>{{ friend[1] }}</strong> - {{ friend[2] }}</li>
        {% endfor %}
    </ul>
</body>
</html>
'''

# --- મેઈન રૂટ ---
@app.route('/college-friends')
@app.route('/game')
def friends_home():
    conn = sqlite3.connect('desi_khata.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM friends')
    all_friends = cursor.fetchall()
    conn.close()
    return render_template_string(FRIENDS_HTML, friends=all_friends, game_message=game_state["message"])

# --- ગેમના રૂટ્સ ---
@app.route('/game/guess', methods=['POST'])
def game_guess():
    guess = request.form.get('guess')
    if guess:
        guess = int(guess)
        game_state["attempts"] += 1
        if guess == game_state["secret_number"]:
            game_state["message"] = f"🎉 અરે વાહ! સાચો જવાબ! તમે {game_state['attempts']} ટ્રાયમાં આંકડો શોધી લીધો! 🥳"
        elif guess < game_state["secret_number"]:
            game_state["message"] = "📉 થોડો મોટો આંકડો ધારો!"
        else:
            game_state["message"] = "📈 થોડો નાનો આંકડો ધારો!"
    return redirect('/college-friends')

@app.route('/game/reset')
def game_reset():
    game_state["secret_number"] = random.randint(1, 10)
    game_state["attempts"] = 0
    game_state["message"] = "મેં મનમાં નવો ૧ થી ૧૦ વચ્ચે એક આંકડો ધારી લીધો છે. બોલો કયો હશે? 🤔"
    return redirect('/college-friends')

# --- મિત્રો ડાયરીના લોજીક રૂટ્સ ---
@app.route('/friends/add', methods=['POST'])
def add_friend():
    name = request.form.get('friend_name')
    phone = request.form.get('friend_phone')
    if name and phone:
        conn = sqlite3.connect('desi_khata.db')
        cursor = conn.cursor()
        cursor.execute('INSERT INTO friends (name, phone) VALUES (?, ?)', (name, phone))
        conn.commit()
        conn.close()
    return redirect('/college-friends')

if __name__ == '__main__':
    app.run(debug=True)
