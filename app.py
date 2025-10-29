

from flask import Flask, request, redirect, render_template, url_for, flash
import sqlite3

app = Flask(__name__)
app.secret_key = 'Unaclavesecreta'

# Función para conectar a la base de datos
def get_db_connection():
    conn = sqlite3.connect("gestor.db")
    conn.row_factory = sqlite3.Row
    return conn

# ───────────────────────────────────────────────
# RUTA PRINCIPAL
# ───────────────────────────────────────────────

@app.route("/")
def index():
    return redirect(url_for('pacientes'))



# ───────────────────────────────────────────────
# RUTAS MÉDICAS
# ───────────────────────────────────────────────

@app.route("/pacientes")
def pacientes():
    conn = get_db_connection()
    pacientes = conn.execute("SELECT * FROM pacientes").fetchall()
    conn.close()
    return render_template("pacientes.html", pacientes=pacientes)

@app.route("/paciente/nuevo", methods=['GET', 'POST'])
def nuevo_paciente():
    if request.method == 'POST':
        nombre = request.form['nombre']
        edad = request.form['edad']
        sexo = request.form['sexo']
        telefono = request.form['telefono']
        conn = get_db_connection()
        conn.execute("INSERT INTO pacientes (nombre, edad, sexo, telefono) VALUES (?, ?, ?, ?)",
                     (nombre, edad, sexo, telefono))
        conn.commit()
        conn.close()
        flash("Paciente registrado", "success")
        return redirect(url_for("pacientes"))
    return render_template("form_pacientes.html")

@app.route("/medicos")
def medicos():
    conn = get_db_connection()
    medicos = conn.execute("SELECT * FROM medicos").fetchall()
    conn.close()
    return render_template("medicos.html", medicos=medicos)

@app.route("/medico/nuevo", methods=['GET', 'POST'])
def nuevo_medico():
    if request.method == 'POST':
        nombre = request.form['nombre']
        especialidad = request.form['especialidad']
        conn = get_db_connection()
        conn.execute("INSERT INTO medicos (nombre, especialidad) VALUES (?, ?)",
                     (nombre, especialidad))
        conn.commit()
        conn.close()
        flash("Médico registrado", "success")
        return redirect(url_for("medicos"))
    return render_template("form_medicos.html")

@app.route("/consultas")
def consultas():
    conn = get_db_connection()
    consultas = conn.execute("""
        SELECT c.id, c.fecha, c.diagnostico,
               p.nombre AS paciente,
               m.nombre AS medico
        FROM consultas c
        JOIN pacientes p ON c.id_paciente = p.id
        JOIN medicos m ON c.id_medico = m.id
    """).fetchall()
    conn.close()
    return render_template("consultas.html", consultas=consultas)

@app.route("/consulta/nueva", methods=['GET', 'POST'])
def nueva_consulta():
    conn = get_db_connection()
    if request.method == 'POST':
        fecha = request.form['fecha']
        id_paciente = request.form['id_paciente']
        id_medico = request.form['id_medico']
        diagnostico = request.form['diagnostico']
        conn.execute("INSERT INTO consultas (id_paciente, id_medico, fecha, diagnostico) VALUES (?, ?, ?, ?)",
                     (id_paciente, id_medico, fecha, diagnostico))
        conn.commit()
        conn.close()
        flash("Consulta registrada", "success")
        return redirect(url_for("consultas"))
    pacientes = conn.execute("SELECT id, nombre FROM pacientes").fetchall()
    medicos = conn.execute("SELECT id, nombre FROM medicos").fetchall()
    conn.close()
    return render_template("form_consultas.html", pacientes=pacientes, medicos=medicos)

@app.route("/historial/<int:id_paciente>")
def historial(id_paciente):
    conn = get_db_connection()
    paciente = conn.execute("SELECT * FROM pacientes WHERE id = ?", (id_paciente,)).fetchone()
    historial = conn.execute("""
        SELECT c.fecha, c.diagnostico, m.nombre AS medico
        FROM consultas c
        JOIN medicos m ON c.id_medico = m.id
        WHERE c.id_paciente = ?
    """, (id_paciente,)).fetchall()
    conn.close()
    return render_template("historial.html", paciente=paciente, historial=historial)

# ───────────────────────────────────────────────
# para eliminar
# ───────────────────────────────────────────────
# medico
@app.route('/medico/eliminar/<int:id>')
def eliminar_medico(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM medicos WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash('Médico eliminado', 'success')
    return redirect(url_for('medicos'))
# paciente
@app.route('/paciente/eliminar/<int:id>')
def eliminar_paciente(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM pacientes WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash('Paciente eliminado', 'success')
    return redirect(url_for('pacientes'))
#consultas
@app.route('/consulta/eliminar/<int:id>')
def eliminar_consulta(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM consultas WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash('Consulta eliminada', 'success')
    return redirect(url_for('consultas'))
  
#PARA EDITAR ------------------
#medico
@app.route("/medico/editar/<int:id>", methods=['GET', 'POST'])
def editar_medico(id):
    conn = get_db_connection()
    medico = conn.execute("SELECT * FROM medicos WHERE id = ?", (id,)).fetchone()

    if request.method == 'POST':
        nombre = request.form['nombre']
        especialidad = request.form['especialidad']
        conn.execute("UPDATE medicos SET nombre = ?, especialidad = ? WHERE id = ?", 
                     (nombre, especialidad, id))
        conn.commit()
        conn.close()
        flash('Médico actualizado', 'success')
        return redirect(url_for('medicos'))

    conn.close()
    return render_template('form_medicos.html', medico=medico)
#paciente
@app.route("/paciente/editar/<int:id>", methods=['GET', 'POST'])
def editar_paciente(id):
    conn = get_db_connection()
    paciente = conn.execute("SELECT * FROM pacientes WHERE id = ?", (id,)).fetchone()

    if request.method == 'POST':
        nombre = request.form['nombre']
        edad = request.form['edad']
        sexo = request.form['sexo']
        telefono = request.form['telefono']
        conn.execute("UPDATE pacientes SET nombre = ?, edad = ?, sexo = ?, telefono = ? WHERE id = ?", 
                     (nombre, edad, sexo, telefono, id))
        conn.commit()
        conn.close()
        flash('Paciente actualizado', 'success')
        return redirect(url_for('pacientes'))

    conn.close()
    return render_template('form_pacientes.html', paciente=paciente)
#consultas

@app.route("/consulta/editar/<int:id>", methods=['GET', 'POST'])
def editar_consulta(id):
    conn = get_db_connection()
    consulta = conn.execute("SELECT * FROM consultas WHERE id = ?", (id,)).fetchone()

    # Para el envío del formulario (POST)
    if request.method == 'POST':
        paciente = request.form['paciente']
        medico = request.form['medico']
        fecha = request.form['fecha']
        diagnostico = request.form['diagnostico']

        conn.execute("""
            UPDATE consultas
            SET paciente = ?, medico = ?, fecha = ?, diagnostico = ?
            WHERE id = ?
        """, (paciente, medico, fecha, diagnostico, id))
        
        conn.commit()
        conn.close()
        flash('Consulta actualizada correctamente', 'success')
        return redirect(url_for('consultas'))
    return render_template('form_consultas.html', consulta=consulta)


#para exel





if __name__ == "__main__":
    app.run(debug=True)