
"""
#funciona

from flask import Flask, send_from_directory,render_template
from flask_restful import Api
from flask_jwt_extended import JWTManager
from datetime import timedelta

# Importamos los resources refiriendo al nuevo destino:
from resources.auth import Registro, Login
from resources.mascotas import Mascotas

app = Flask(__name__)
api = Api(app)

# Generamos una clave secreta para encriptar, y un tiempo de expiración de token
# Esto no debería estar aquí, sino en un archivo .env
app.config["JWT_SECRET_KEY"] = "supersecreto"  
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(minutes=30)
app.config['JWT_VERIFY_SUB'] = False

# Generamos un gestor de claves JWT con nuestra app.
jwt = JWTManager(app)

# Rutas:
api.add_resource(Registro, "/registro") # Ruta para cualquier request por post
api.add_resource(Login, "/login")       # Ruta para cualquier request por post

# Agregamos una nueva ruta. Acepta dos variantes: con o sin parámetro id_mascota
api.add_resource(Mascotas, "/mascotas", "/mascotas/<int:id_mascota>")

@app.route("/")
def index():
    return render_template("login.html")


@app.route("/login.html")
def login_page():
    return render_template("login.html")

@app.route("/mascotas.html")
def mascotas_page():
    return render_template("mascotas.html")

@app.route("/veterinarios.html")
def veterinarios_page():
    return render_template("veterinarios.html")

@app.route("/static/<path:filename>")
def static_files(filename):
    return send_from_directory("static", filename)

if __name__ == "__main__":
    app.run(debug=True)

"""

from flask import Flask, render_template, send_from_directory
from flask_restful import Api
from flask_jwt_extended import JWTManager
from datetime import timedelta

# Importamos los resources (tu lógica de API)
from resources.auth import Registro, Login
from resources.mascotas import Mascotas

# --- CONFIGURACIÓN BASE ---
app = Flask(__name__, template_folder="templates", static_folder="static")

# 🔐 Configuración de seguridad JWT
app.config["JWT_SECRET_KEY"] = "supersecreto"  # ⚠️ mover a .env en producción
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(minutes=30)
app.config["JWT_VERIFY_SUB"] = False  # evita errores de validación en algunos entornos

# Inicializamos extensiones
api = Api(app)
jwt = JWTManager(app)

# --- ENDPOINTS REST ---
api.add_resource(Registro, "/registro")                       # POST: crear usuario
api.add_resource(Login, "/login")                             # POST: login y token
api.add_resource(Mascotas, "/mascotas", "/mascotas/<int:id_mascota>")  # CRUD mascotas

# --- RUTAS DE FRONTEND ---
@app.route("/")
def home():
    return render_template("login.html")

@app.route("/login.html")
def login_page():
    return render_template("login.html")

@app.route("/mascotas.html")
def mascotas_page():
    return render_template("mascotas.html")

@app.route("/veterinarios.html")
def veterinarios_page():
    return render_template("veterinarios.html")

# --- SERVICIO DE ARCHIVOS ESTÁTICOS (CSS, JS, etc.) ---
# Esto asegura que funcione incluso si el servidor se ejecuta desde otra carpeta.
@app.route("/static/<path:filename>")
def static_files(filename):
    return send_from_directory(app.static_folder, filename)

# --- EJECUCIÓN DEL SERVIDOR ---
if __name__ == "__main__":
    app.run(debug=True)
