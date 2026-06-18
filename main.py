from fastapi import FastAPI
from database.database import Base, engine
from routers import todo

Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(todo.router, prefix="/todos", tags=["Todos"])

# TODO: Add a global exception handler so uncaught errors don't leak stack traces to clients

@app.get("/")
def read_root():
    return {"message": "Welcome to the Enhanced FastAPI Todo App!"}
