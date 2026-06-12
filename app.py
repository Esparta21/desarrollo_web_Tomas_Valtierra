from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from sqlalchemy import func
import re, os

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://cc5002:programacionweb@localhost:3306/tarea2'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024

db = SQLAlchemy(app)

# ── Modelos ───────────────────────────────────────────────────────────────────

class Region(db.Model):
    __tablename__ = 'region'
    id      = db.Column(db.Integer, primary_key=True)
    nombre  = db.Column(db.String(200), nullable=False)
    comunas = db.relationship('Comuna', backref='region')

class Comuna(db.Model):
    __tablename__ = 'comuna'
    id        = db.Column(db.Integer, primary_key=True)
    nombre    = db.Column(db.String(200), nullable=False)
    region_id = db.Column(db.Integer, db.ForeignKey('region.id'), nullable=False)

class Miembro(db.Model):
    __tablename__ = 'miembro'
    id             = db.Column(db.Integer, primary_key=True)
    nombre         = db.Column(db.String(255), nullable=False)
    email          = db.Column(db.String(80), nullable=False)
    telefono       = db.Column(db.String(15), nullable=False)
    fecha_registro = db.Column(db.DateTime, nullable=False, default=datetime.now)
    comuna_id      = db.Column(db.Integer, db.ForeignKey('comuna.id'), nullable=False)
    comuna         = db.relationship('Comuna', backref='miembros')
    actividades    = db.relationship('Actividad', backref='miembro')

class Actividad(db.Model):
    __tablename__ = 'actividad'
    id          = db.Column(db.Integer, primary_key=True)
    miembro_id  = db.Column(db.Integer, db.ForeignKey('miembro.id'), nullable=False)
    dia         = db.Column(db.Enum('lunes','martes','miércoles','jueves','viernes','sábado','domingo'), nullable=False)
    hora_inicio = db.Column(db.String(5), nullable=False)
    duracion    = db.Column(db.String(5), nullable=False)
    tipo        = db.Column(db.Enum('arte','deporte','tecnología','social','recreación','otra'), nullable=False)
    nombre      = db.Column(db.String(45), nullable=False)
    descripcion = db.Column(db.Text, nullable=True)
    fotos       = db.relationship('Foto', backref='actividad')
    comentarios = db.relationship('Comentario', backref='actividad')

class Foto(db.Model):
    __tablename__ = 'foto'
    id             = db.Column(db.Integer, primary_key=True)
    ruta_archivo   = db.Column(db.String(300), nullable=False)
    nombre_archivo = db.Column(db.String(300), nullable=False)
    actividad_id   = db.Column(db.Integer, db.ForeignKey('actividad.id'), nullable=False)

class Comentario(db.Model):
    __tablename__ = 'comentario'
    id          = db.Column(db.Integer, primary_key=True)
    nombre      = db.Column(db.String(80), nullable=False)
    texto       = db.Column(db.String(300), nullable=False)
    fecha       = db.Column(db.DateTime, nullable=False, default=datetime.now)
    actividad_id = db.Column(db.Integer, db.ForeignKey('actividad.id'), nullable=False)

# ── Rutas principales ─────────────────────────────────────────────────────────

@app.route('/')
def index():
    ultimos = Miembro.query.order_by(Miembro.fecha_registro.desc()).limit(5).all()
    return render_template('ruta.html', ultimos=ultimos)


@app.route('/registro', methods=['GET', 'POST'])
def registro():
    regiones = Region.query.order_by(Region.nombre).all()

    if request.method == 'GET':
        return render_template('registro.html', regiones=regiones, errores={}, datos={})

    errores = {}
    datos   = request.form

    nombre    = datos.get('nombre', '').strip()
    email     = datos.get('email', '').strip()
    telefono  = datos.get('telefono', '').strip()
    comuna_id = datos.get('comuna_id', '').strip()

    if len(nombre) < 2:
        errores['nombre'] = 'Ingrese su nombre (mínimo 2 caracteres).'
    if not re.match(r'^[^\s@]+@[^\s@]+\.[^\s@]+$', email):
        errores['email'] = 'Ingrese un correo electrónico válido.'
    if not telefono or not re.match(r'^\+?[\d\s\-\(\)\.]{7,15}$', telefono):
        errores['telefono'] = 'Ingrese un teléfono válido.'
    if not comuna_id:
        errores['comuna_id'] = 'Seleccione una comuna.'
    else:
        if not db.session.get(Comuna, int(comuna_id)):
            errores['comuna_id'] = 'Comuna inválida.'

    nombres_act = request.form.getlist('act_nombre[]')
    tipos_act   = request.form.getlist('act_tipo[]')
    dias_act    = request.form.getlist('act_dia[]')
    horas_act   = request.form.getlist('act_hora_inicio[]')
    duraciones  = request.form.getlist('act_duracion[]')

    dias_validos  = ['lunes','martes','miércoles','jueves','viernes','sábado','domingo']
    tipos_validos = ['arte','deporte','tecnología','social','recreación','otra']

    if len(nombres_act) == 0:
        errores['actividades'] = 'Debe agregar al menos una actividad.'
    else:
        for i, (nom, tipo, dia, hora, dur) in enumerate(zip(nombres_act, tipos_act, dias_act, horas_act, duraciones)):
            if not nom.strip():
                errores[f'act_{i}_nombre'] = f'Actividad {i+1}: ingrese un nombre.'
            if tipo not in tipos_validos:
                errores[f'act_{i}_tipo'] = f'Actividad {i+1}: tipo inválido.'
            if dia not in dias_validos:
                errores[f'act_{i}_dia'] = f'Actividad {i+1}: día inválido.'
            if not re.match(r'^\d{2}:\d{2}$', hora):
                errores[f'act_{i}_hora'] = f'Actividad {i+1}: hora inválida.'
            if not re.match(r'^\d{1,2}:\d{2}$', dur):
                errores[f'act_{i}_duracion'] = f'Actividad {i+1}: duración inválida.'
            archivos = request.files.getlist(f'act_fotos_{i}[]')
            if not any(f.filename for f in archivos):
                errores[f'act_{i}_fotos'] = f'Actividad {i+1}: adjunte al menos un archivo.'

    if errores:
        return render_template('registro.html', regiones=regiones, errores=errores, datos=datos)

    miembro = Miembro(
        nombre=nombre, email=email, telefono=telefono,
        comuna_id=int(comuna_id), fecha_registro=datetime.now()
    )
    db.session.add(miembro)
    db.session.flush()

    descripciones = request.form.getlist('act_descripcion[]')
    for i, (nom, tipo, dia, hora, dur) in enumerate(zip(nombres_act, tipos_act, dias_act, horas_act, duraciones)):
        desc = descripciones[i].strip() if i < len(descripciones) else ''
        actividad = Actividad(
            miembro_id=miembro.id, nombre=nom.strip(), tipo=tipo,
            dia=dia, hora_inicio=hora, duracion=dur, descripcion=desc or None
        )
        db.session.add(actividad)
        db.session.flush()

        archivos = request.files.getlist(f'act_fotos_{i}[]')
        for archivo in archivos:
            if archivo and archivo.filename:
                nombre_unico = f"{datetime.now().strftime('%Y%m%d%H%M%S%f')}_{archivo.filename}"
                ruta = os.path.join(app.config['UPLOAD_FOLDER'], nombre_unico)
                archivo.save(ruta)
                db.session.add(Foto(actividad_id=actividad.id, nombre_archivo=archivo.filename, ruta_archivo=ruta))

    db.session.commit()
    return redirect(url_for('index', ok='Miembro registrado exitosamente.'))


@app.route('/listado')
def listado():
    POR_PAGINA = 10
    pagina  = request.args.get('pagina', 1, type=int)
    total   = Miembro.query.count()
    paginas = max(1, -(-total // POR_PAGINA))
    pagina  = max(1, min(pagina, paginas))

    miembros = (Miembro.query.order_by(Miembro.nombre)
                .offset((pagina - 1) * POR_PAGINA).limit(POR_PAGINA).all())

    return render_template('listado.html', miembros=miembros,
                           pagina=pagina, paginas=paginas, total=total)


@app.route('/miembro/<int:id>')
def miembro(id):
    m = db.session.get(Miembro, id)
    if not m:
        return 'Miembro no encontrado', 404
    return render_template('miembro.html', m=m)


# ── Estadísticas ──────────────────────────────────────────────────────────────


@app.route('/comentarios')
def comentarios():
    # Obtener todas las actividades con su miembro para mostrarlas en la página
    actividades = Actividad.query.join(Miembro).order_by(Miembro.nombre, Actividad.nombre).all()
    return render_template('comentarios.html', actividades=actividades)


@app.route('/estadisticas')
def estadisticas():
    return render_template('estadisticas.html')


@app.route('/api/miembros-por-dia')
def api_miembros_por_dia():
    # Cuenta miembros agrupados por fecha de registro (solo la fecha, sin hora)
    resultados = (db.session.query(
            func.date(Miembro.fecha_registro).label('dia'),
            func.count(Miembro.id).label('total')
        )
        .group_by(func.date(Miembro.fecha_registro))
        .order_by(func.date(Miembro.fecha_registro))
        .all())
    return jsonify([{'dia': str(r.dia), 'total': r.total} for r in resultados])


@app.route('/api/actividades-por-tipo')
def api_actividades_por_tipo():
    # Cuenta actividades agrupadas por tipo
    resultados = (db.session.query(
            Actividad.tipo,
            func.count(Actividad.id).label('total')
        )
        .group_by(Actividad.tipo)
        .all())
    return jsonify([{'tipo': r.tipo, 'total': r.total} for r in resultados])


@app.route('/api/actividades-por-comuna')
def api_actividades_por_comuna():
    # Cuenta actividades agrupadas por la comuna del miembro que las registró
    resultados = (db.session.query(
            Comuna.nombre.label('comuna'),
            func.count(Actividad.id).label('total')
        )
        .join(Miembro, Miembro.comuna_id == Comuna.id)
        .join(Actividad, Actividad.miembro_id == Miembro.id)
        .group_by(Comuna.nombre)
        .order_by(func.count(Actividad.id).desc())
        .all())
    return jsonify([{'comuna': r.comuna, 'total': r.total} for r in resultados])


# ── Comentarios ───────────────────────────────────────────────────────────────

@app.route('/api/comentarios/<int:actividad_id>')
def api_get_comentarios(actividad_id):
    # Devuelve los comentarios de una actividad en JSON, ordenados por fecha
    actividad = db.session.get(Actividad, actividad_id)
    if not actividad:
        return jsonify({'error': 'Actividad no encontrada'}), 404

    comentarios = (Comentario.query
                   .filter_by(actividad_id=actividad_id)
                   .order_by(Comentario.fecha.desc())
                   .all())
    return jsonify([{
        'nombre': c.nombre,
        'texto':  c.texto,
        'fecha':  c.fecha.strftime('%d/%m/%Y %H:%M')
    } for c in comentarios])


@app.route('/api/comentarios/<int:actividad_id>', methods=['POST'])
def api_post_comentario(actividad_id):
    # Recibe JSON, valida server-side e inserta el comentario
    actividad = db.session.get(Actividad, actividad_id)
    if not actividad:
        return jsonify({'error': 'Actividad no encontrada'}), 404

    datos  = request.get_json()
    nombre = datos.get('nombre', '').strip() if datos else ''
    texto  = datos.get('texto', '').strip()  if datos else ''

    errores = {}
    if len(nombre) < 3 or len(nombre) > 80:
        errores['nombre'] = 'El nombre debe tener entre 3 y 80 caracteres.'
    if len(texto) < 5:
        errores['texto'] = 'El comentario debe tener al menos 5 caracteres.'

    if errores:
        return jsonify({'errores': errores}), 400

    comentario = Comentario(
        nombre=nombre,
        texto=texto,
        fecha=datetime.now(),
        actividad_id=actividad_id
    )
    db.session.add(comentario)
    db.session.commit()
    return jsonify({'ok': True}), 201


if __name__ == '__main__':
    app.run(debug=True)
