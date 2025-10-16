# import json
# from flask import request
# from flask_restful import Resource
# from flask_jwt_extended import jwt_required, get_jwt_identity

# archivo_mascotas = "data/mascotas.json"

# # --- Funciones auxiliares ---
# def cargar_mascotas():
#     try:
#         with open(archivo_mascotas, "r") as f:
#             return json.load(f)
#     except (FileNotFoundError, json.JSONDecodeError):
#         return {}

# def guardar_mascotas(mascotas):
#     with open(archivo_mascotas, "w") as f:
#         json.dump(mascotas, f, indent=4, ensure_ascii=False)


# # --- Resource Mascotas ---
# class Mascotas(Resource):
#     @jwt_required()
#     def get(self):
#         """Cliente: obtiene sus mascotas / Veterinario: ve todas."""
#         identidad = get_jwt_identity()
#         mascotas = cargar_mascotas()

#         if identidad["role"] == "veterinario":
#             return mascotas, 200
#         else:
#             # Filtra solo las del cliente actual
#             propias = {k:v for k,v in mascotas.items() if v["duenio"] == identidad["username"]}
#             return propias, 200


#     @jwt_required()
#     def post(self):
#         """Cliente agrega mascota con motivo y tipo"""
#         identidad = get_jwt_identity()
#         data = request.get_json()
#         mascotas = cargar_mascotas()

#         # Solo cliente puede registrar
#         if identidad["role"] != "cliente":
#             return {"message": "Solo los clientes pueden registrar mascotas."}, 403

#         nuevo_id = str(len(mascotas) + 1)
#         mascota = {
#             "id": nuevo_id,
#             "nombre": data.get("nombre"),
#             "tipo": data.get("tipo"),
#             "duenio": identidad["username"],
#             "motivo": data.get("motivo"),
#             "turno": data.get("turno", ""),  # vacío hasta que el veterinario lo fije
#             "diagnostico": data.get("diagnostico", "")
#         }

#         mascotas[nuevo_id] = mascota
#         guardar_mascotas(mascotas)
#         return {"message": "Mascota registrada correctamente.", "mascota": mascota}, 201


#     @jwt_required()
#     def put(self, id_mascota):
#         """Veterinario actualiza turno y diagnóstico"""
#         identidad = get_jwt_identity()
#         if identidad["role"] != "veterinario":
#             return {"message": "Solo los veterinarios pueden actualizar registros."}, 403

#         data = request.get_json()
#         mascotas = cargar_mascotas()

#         if str(id_mascota) not in mascotas:
#             return {"message": "Mascota no encontrada."}, 404

#         mascota = mascotas[str(id_mascota)]
#         mascota["turno"] = data.get("turno", mascota["turno"])
#         mascota["diagnostico"] = data.get("diagnostico", mascota["diagnostico"])

#         mascotas[str(id_mascota)] = mascota
#         guardar_mascotas(mascotas)
#         return {"message": "Datos actualizados correctamente.", "mascota": mascota}, 200


#     @jwt_required()
#     def delete(self, id_mascota):
#         """Veterinario elimina mascota"""
#         identidad = get_jwt_identity()
#         if identidad["role"] != "veterinario":
#             return {"message": "Solo los veterinarios pueden eliminar mascotas."}, 403

#         mascotas = cargar_mascotas()

#         if str(id_mascota) not in mascotas:
#             return {"message": "Mascota no encontrada."}, 404

#         del mascotas[str(id_mascota)]
#         guardar_mascotas(mascotas)
#         return {"message": "Mascota eliminada correctamente."}, 200

import json
from flask import request
from flask_restful import Resource
from flask_jwt_extended import jwt_required, get_jwt_identity

archivo_mascotas = "data/mascotas.json"

def cargar_mascotas():
    try:
        with open(archivo_mascotas, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def guardar_mascotas(mascotas):
    with open(archivo_mascotas, "w") as f:
        json.dump(mascotas, f, indent=4, ensure_ascii=False)

class Mascotas(Resource):
    @jwt_required()
    def get(self):
        identidad = get_jwt_identity()
        mascotas = cargar_mascotas()
        if identidad["role"] == "veterinario":
            return mascotas, 200
        else:
            propias = {k:v for k,v in mascotas.items() if v["duenio"] == identidad["username"]}
            return propias, 200

    @jwt_required()
    def post(self):
        identidad = get_jwt_identity()
        data = request.get_json()
        mascotas = cargar_mascotas()

        if identidad["role"] != "cliente":
            return {"message": "Solo los clientes pueden registrar mascotas."}, 403

        nuevo_id = str(len(mascotas) + 1)
        mascota = {
            "id": nuevo_id,
            "nombre": data.get("nombre"),
            "tipo": data.get("tipo"),
            "duenio": identidad["username"],
            "duenio_nombre": data.get("duenio_nombre", ""),
            "motivo": data.get("motivo"),
            "turno_solicitado": data.get("turno_solicitado", False),
            "turno": data.get("turno", ""),
            "diagnostico": data.get("diagnostico", "")
        }

        mascotas[nuevo_id] = mascota
        guardar_mascotas(mascotas)
        return {"message": "Mascota registrada correctamente.", "mascota": mascota}, 201

    @jwt_required()
    def put(self, id_mascota):
        identidad = get_jwt_identity()
        data = request.get_json()
        mascotas = cargar_mascotas()

        if str(id_mascota) not in mascotas:
            return {"message": "Mascota no encontrada."}, 404

        mascota = mascotas[str(id_mascota)]

        # Si el cliente edita su mascota:
        if identidad["role"] == "cliente" and mascota["duenio"] == identidad["username"]:
            mascota["nombre"] = data.get("nombre", mascota["nombre"])
            mascota["tipo"] = data.get("tipo", mascota["tipo"])
            mascota["motivo"] = data.get("motivo", mascota["motivo"])
            mascota["turno_solicitado"] = data.get("turno_solicitado", mascota["turno_solicitado"])

        # Si el veterinario edita el turno o diagnóstico:
        elif identidad["role"] == "veterinario":
            mascota["turno"] = data.get("turno", mascota["turno"])
            mascota["diagnostico"] = data.get("diagnostico", mascota["diagnostico"])

        else:
            return {"message": "No tiene permiso para modificar esta mascota."}, 403

        mascotas[str(id_mascota)] = mascota
        guardar_mascotas(mascotas)
        return {"message": "Datos actualizados correctamente.", "mascota": mascota}, 200

    @jwt_required()
    def delete(self, id_mascota):
        identidad = get_jwt_identity()
        mascotas = cargar_mascotas()

        if str(id_mascota) not in mascotas:
            return {"message": "Mascota no encontrada."}, 404

        mascota = mascotas[str(id_mascota)]
        if identidad["role"] != "veterinario" and mascota["duenio"] != identidad["username"]:
            return {"message": "No tiene permiso para eliminar esta mascota."}, 403

        del mascotas[str(id_mascota)]
        guardar_mascotas(mascotas)
        return {"message": "Mascota eliminada correctamente."}, 200