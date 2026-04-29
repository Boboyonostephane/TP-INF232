from flask import Flask, render_template, request, redirect
import mysql.connector



app = Flask(__name__)

db = mysql.connector.connect(
	host = "localhost",
	user = "flaskuser",
	password = "1234",
	database = "Hopital"
	)

cursor = db.cursor()
@app.route('/')
def index():
	return render_template("index.html")


@app.route('/submit', methods = ['POST'])
def submit():
    if not request.form['Poids'] or not request.form['Taille']:
        return "Tous les champs sont obligatoires"

    try:
        poids = float(request.form['Poids'])
        taille = float(request.form['Taille'])
    except ValueError:
        return "Valeurs invalides"
    
    if poids <= 0 or taille <= 0:
        return "Les valeurs doivent être positives!"

    sql = 'INSERT INTO Nouveau_ne(Poids, Taille) VALUES(%s, %s)'
    cursor.execute(sql, (poids, taille))
    db.commit()

    return redirect('/data')

@app.route('/data')
def data():
	cursor.execute('SELECT * FROM Nouveau_ne')
	data = cursor.fetchall()
	return render_template('data.html',data=data) 

@app.route('/edit/<int:id>')
def edit(id):

    cursor.execute("SELECT * FROM Nouveau_ne WHERE id = %s", (id,))
    baby = cursor.fetchone()

    if baby is None:
        return "Bébé introuvable"

    return render_template("edit.html", baby=baby)

@app.route('/update/<int:id>', methods=['POST'])
def update(id):
    poids = request.form['Poids']
    taille = request.form['Taille']
    cursor.execute("UPDATE Nouveau_ne SET Poids = %s, Taille = %s WHERE id = %s", (poids, taille, id))

    db.commit()

    return redirect('/data')

@app.route('/delete/<int:id>')
def delete(id):

    cursor.execute("SELECT * FROM Nouveau_ne WHERE id = %s", (id,))
    baby = cursor.fetchone()

    if baby is None:
        return "Bébé introuvable"

    cursor.execute("DELETE FROM Nouveau_ne WHERE id = %s", (id,))
    db.commit()

    return redirect('/data')

@app.route('/stats')
def stats():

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

import os

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 5000)))
