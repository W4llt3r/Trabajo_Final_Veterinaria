import bcrypt
import json

clientes = {
        "doc1": {"password": "doc1", "role": "veterinario"},
        "doc2": {"password": "doc2", "role": "veterinario"},
        "german": {"password": "ger123", "role": "cliente"}
}

for cliente in clientes:
    clave_sin_encriptar = clientes[cliente]["password"]
    clave_encriptada = bcrypt.hashpw(clave_sin_encriptar.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    clientes[cliente]["password"] = clave_encriptada

with open("data/users.json", "w") as archivo:
    json.dump(clientes, archivo, indent=4, ensure_ascii = False)
