import logging
from pydoc import text

from fastapi import FastAPI, HTTPException, Path, Query, Request, Response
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


def representar_pets(pet):
    return {
        "id": pet["id"],
        "nome": pet["nome"],
        "especie": pet["especie"],
    }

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
