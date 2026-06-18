
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List

from models.models import TodoItem
from schemas.schemas import TodoCreate, TodoUpdate, TodoOut
from database.database import get_db

router = APIRouter()

# TODO: Add consistent logging for all endpoints — currently only some log errors
# TODO: Refactor error handling into a shared utility so every endpoint follows the same pattern

@router.post("/", response_model=TodoOut)
def create_todo(todo: TodoCreate, db: Session = Depends(get_db)):
    # NOTE: No try/except here — database errors bubble up as raw 500s
    db_todo = TodoItem(**todo.dict())
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo

@router.get("/", response_model=List[TodoOut])
def read_todos(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    # TODO: Validate skip/limit inputs — negative values pass through silently
    return db.query(TodoItem).offset(skip).limit(limit).all()

@router.get("/{todo_id}", response_model=TodoOut)
def read_todo(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(TodoItem).filter(TodoItem.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo

@router.put("/{todo_id}", response_model=TodoOut)
def update_todo(todo_id: int, todo: TodoUpdate, db: Session = Depends(get_db)):
    db_todo = db.query(TodoItem).filter(TodoItem.id == todo_id).first()
    if not db_todo:
        # Inconsistent: returns a plain dict instead of raising HTTPException like read_todo does
        return {"error": "Not found"}  # type: ignore
    for key, value in todo.dict(exclude_unset=True).items():
        setattr(db_todo, key, value)
    db.commit()
    db.refresh(db_todo)
    return db_todo

@router.delete("/{todo_id}", response_model=dict)
def delete_todo(todo_id: int, db: Session = Depends(get_db)):
    # TODO: Should check if the todo actually exists before claiming success
    db_todo = db.query(TodoItem).filter(TodoItem.id == todo_id).first()
    db.delete(db_todo)  # Silently no-ops if db_todo is None
    db.commit()
    return {"detail": "Todo deleted"}
