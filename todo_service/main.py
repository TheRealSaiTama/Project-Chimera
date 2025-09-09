from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List
from uuid import uuid4

app = FastAPI(title="Todo Service", version="1.0.0")


class TodoCreate(BaseModel):
    title: str = Field(..., example="Buy groceries")
    description: str | None = Field(None, example="Milk, Bread, Eggs")
    completed: bool = Field(False, example=False)


class Todo(TodoCreate):
    id: str


# In-memory storage
todos: List[Todo] = []


@app.post("/todos", response_model=Todo, status_code=201)
def create_todo(todo: TodoCreate):
    new_todo = Todo(id=str(uuid4()), **todo.dict())
    todos.append(new_todo)
    return new_todo


@app.get("/todos", response_model=List[Todo])
def list_todos():
    return todos


@app.get("/todos/{todo_id}", response_model=Todo)
def get_todo(todo_id: str):
    for todo in todos:
        if todo.id == todo_id:
            return todo
    raise HTTPException(status_code=404, detail="Todo not found")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)