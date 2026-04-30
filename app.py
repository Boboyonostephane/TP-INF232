from flask import Flask, render_template, request, redirect
import sqlite3
import os

app = Flask(__name__)


BASE_DIR = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(BASE_DIR, "database.db")



def get_db():
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn



with get_db() as conn:
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Nouveau_ne (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Poids REAL,
            Taille REAL
        )
    """)
    conn.commit()


@app.route('/')
def index():
    return render_template("index.html")


@app.route('/submit', methods=['POST'])
def submit():

    poids = request.form.get('Poids')
    taille = request.form.get('Taille')

    if not poids or not taille:
        return "Tous les champs sont obligatoires"

    try:
        poids = float(poids)
        taille = float(taille)
    except ValueError:
        return "Valeurs invalides"

    if poids <= 0 or taille <= 0:
        return "Les valeurs doivent être positives!"

    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO Nouveau_ne (Poids, Taille) VALUES (?, ?)',
            (poids, taille)
        )
        conn.commit()

    return redirect('/data')


@app.route('/data')
def data():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM Nouveau_ne')
        data = cursor.fetchall()

    return render_template('data.html', data=data)


@app.route('/edit/<int:id>')
def edit(id):

    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Nouveau_ne WHERE id = ?", (id,))
        baby = cursor.fetchone()

    if baby is None:
        return "Bébé introuvable"

    return render_template("edit.html", baby=baby)


@app.route('/update/<int:id>', methods=['POST'])
def update(id):

    poids = request.form.get('Poids')
    taille = request.form.get('Taille')

    if not poids or not taille:
        return "Tous les champs sont obligatoires"

    try:
        poids = float(poids)
        taille = float(taille)
    except ValueError:
        return "Valeurs invalides"

    if poids <= 0 or taille <= 0:
        return "Les valeurs doivent être positives!"

    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE Nouveau_ne SET Poids = ?, Taille = ? WHERE id = ?",
            (poids, taille, id)
        )
        conn.commit()

    return redirect('/data')


@app.route('/delete/<int:id>')
def delete(id):

    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Nouveau_ne WHERE id = ?", (id,))
        conn.commit()

    return redirect('/data')


@app.route('/stats')
def stats():

    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                COUNT(*),
                AVG(Poids),
                AVG(Taille),
                MIN(Poids),
                MAX(Poids),
                MIN(Taille),
                MAX(Taille)
            FROM Nouveau_ne
        """)
        result = cursor.fetchone()

    stats = {
        "total": result[0],
        "poids_moyen": result[1],
        "taille_moyenne": result[2],
        "poids_min": result[3],
        "poids_max": result[4],
        "taille_min": result[5],
        "taille_max": result[6]
    }

    return render_template("stats.html", stats=stats)



if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 5000)))