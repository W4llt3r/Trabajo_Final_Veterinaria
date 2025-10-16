import os
import json
import bcrypt
from flask import request
from flask_restful import Resource
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity

# En un proyecto real, esto estaría en una base de datos
archivo_de_clientes = "data/users.json"

# Funciones auxiliares, no corresponden a resources:
def cargar_clientes():
    if not os.path.exists(archivo_de_clientes):
        return {}
    with open(archivo_de_clientes, "r") as f:
        return json.load(f)

def guardar_clientes(clientes):
    with open(archivo_de_clientes, "w") as f:
        json.dump(clientes, f, indent=4, ensure_ascii = False)

def verificar_password(password, hashed):
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))

def encriptar_password(password):
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

# Recursos:
class Registro(Resource):
    def post(self):
        data = request.get_json()
        username = data.get("username")
        password = data.get("password")
        role = data.get("role", "cliente")

        if not username or not password:
            return {"message": "Faltan datos"}, 400

        clientes = cargar_clientes()
        if username in clientes:
            return {"message": "cliente ya existe"}, 400
        
    
        clientes[username] = {
            "password": encriptar_password(password),
            "role": role
        }
        guardar_clientes(clientes)
        return {"message": f"Cliente {username} registrado con éxito"}, 201


class Login(Resource):
    @jwt_required(optional=True)
    def post(self):
        
        # Si el cliente ya está logueado (el request llega con token),
        # retornamos un status code 400:
        cliente = get_jwt_identity() # Si no hay token, será None
        if cliente:
            return {"message": "El clientes ya está logueado"}, 400

        data = request.get_json()
        username = data.get("username")
        password = data.get("password")

        clientes = cargar_clientes()
        cliente = clientes.get(username)

        if not cliente or not verificar_password(password, cliente["password"]):
            return {"message": "Credenciales inválidas"}, 401
        
        
        # Creamos el token JWT y se lo retornamos al usuario
        access_token = create_access_token(identity={"username": username, "role": cliente["role"]})
        return {"access_token": access_token}, 200
