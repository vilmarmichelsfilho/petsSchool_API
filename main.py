import logging

from fastapi import FastAPI, HTTPException, Path, Request
from fastapi.responses import JSONResponse
from mysql.connector import Error as MySQLError

from database import executar_sql

app = FastAPI(title="API de petsSchool — Aula 1")


@app.exception_handler(MySQLError)
def erro_de_banco(request: Request, exc: MySQLError):
    logging.getLogger("uvicorn.error").error("Erro no MySQL: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Não foi possível acessar o banco de dados."},
    )

def representar_tutores(tutor):
    return {
        "id": tutor["id"],
        "nome": tutor["nome"],
        "telefone": tutor["telefone"],
        "email": tutor["email"],
        "dataNascimento": tutor["dataNascimento"],
    }

@app.get("/tutores")
def listar_tutores():
    sql = "SELECT id, nome, telefone, email, dataNascimento FROM tutores"
    tutores = executar_sql(sql)

    return {
        "dados": [representar_tutores(tutor) for tutor in tutores],
        "didatica": {"sql": sql, "parametros": []},
    }

@app.get("/tutores/{id}")
def consultar_tutor(id: int = Path(gt=0)):
    sql = "SELECT id, nome, telefone, email, dataNascimento FROM tutores WHERE id = %s"
    parametros = (id,)
    tutores = executar_sql(sql, parametros)

    if not tutores:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    return {
        "dados": representar_tutores(tutores[0]),
        "didatica": {"sql": sql, "parametros": list(parametros)},
    }

@app.post("/tutores")
def cadastrar_tutor(nome: str, telefone: str, email: str, dataNascimento: str):
    sql = """
        INSERT INTO tutores (nome, telefone, email, dataNascimento)
        VALUES (%s, %s, %s, %s)
    """

    executar_sql(sql, (
        nome,
        telefone,
        email,
        dataNascimento
    ))

    return {"mensagem": "Tutor cadastrado com sucesso!"}

def representar_pets(pet):
    return {
        "id": pet["id"],
        "nome": pet["nome"],
        "especie": pet["especie"],
    }

@app.post("/pets")
def cadastrar_pet(nome: str, especie: str, tutorId: int):
    sql = """
        INSERT INTO pets (nome, especie, tutorId)
        VALUES (%s, %s, %s)
    """

    executar_sql(sql, (nome, especie, tutorId))
    return {"mensagem": "Pet cadastrado com sucesso!"}

@app.get("/pets")
def listar_pets():
    sql = "SELECT id, nome, especie FROM pets"
    pets = executar_sql(sql)

    return {
        "dados": [representar_pets(pet) for pet in pets],
        "didatica": {"sql": sql, "parametros": []},
    }
@app.get("/pets/{id}")
def consultar_pet(id: int = Path(gt=0)):
    sql = "SELECT id, nome, especie FROM pets WHERE id = %s"
    parametros = (id,)
    pets = executar_sql(sql, parametros)

    if not pets:
        raise HTTPException(status_code=404, detail="Pet não encontrado")

    return {
        "dados": representar_pets(pets[0]),
        "didatica": {"sql": sql, "parametros": list(parametros)},
    }
