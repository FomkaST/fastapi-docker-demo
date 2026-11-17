from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse

app = FastAPI()

@app.get("/hello", status_code=status.HTTP_200_OK)
def hello():
    return {"msg": "hello"}

@app.post("/echo", status_code=status.HTTP_201_CREATED)
def echo(name: str):
    if not name:
        raise HTTPException(status_code=400, detail="name is empty")
    return {"you_sent": name}

@app.put("/double", status_code=status.HTTP_200_OK)
def double(x: int):
    if x < 0:
        raise HTTPException(status_code=404, detail="negative not allowed")
    return {"result": x * 2}

@app.delete("/bye", status_code=status.HTTP_204_NO_CONTENT)
def bye():
    return None