from fastapi import FastAPI , HTTPException , Request 
from pydantic import BaseModel , Field 
import logging
from typing import Literal
import db

app = FastAPI()

@app.middleware("http")
async def log_requests(request: Request, call_next):
    response = await call_next(request)
    logging.info(request.method + " " + request.url.path + " -> " + str(response.status_code))
    return response

class TicketCreate(BaseModel):
    customer_name: str = Field(min_length=1, max_length=100)
    title: str = Field(min_length=1, max_length=150)
    description: str = Field(min_length=1)
    priority: Literal["LOW", "MEDIUM", "HIGH"]

class Status(BaseModel):
    status:Literal["CLOSED","IN_PROGRESS"]

@app.get("/tickets/summary")
def get_summary():
    return db.get_summery()

@app.post("/tickets",status_code=201)
def create_ticket(ticket: TicketCreate):
    try:
        t1 = {"customer_name": ticket.customer_name,
            "title": ticket.title,
            "description": ticket.description,
            "priority": ticket.priority,
            "status": "OPEN"}
        db.create_ticket(t1)
        return t1
    except Exception as e:
        raise HTTPException(status_code=500, detail=e)

@app.get("/tickets")
def get_ticket(priority:str | None = None ,status:str | None = None):
    found = db.get_tickets(priority,status)
    if not found:
        raise HTTPException(status_code=404,detail="not found")
    return found

@app.get("/tickets/{ticket_id}")
def get_by_id(ticket_id:int):
    found = db.get_ticket_by_id(ticket_id)
    if not found:
        raise HTTPException(status_code=404,detail="Ticket not found")
    return found
   

@app.patch("/tickets/{ticket_id}/status",status_code=200)
def upadate_status(ticket_id : int,status:Status):
    found = db.get_ticket_by_id(ticket_id)
    if not found:
        raise HTTPException(status_code=404,detail="Ticket not found")
    
    if status.status == found["status"]:
        raise HTTPException(status_code=409)
    
    if status.status == "CLOSED":
        db.update_status(new_status=status.status,id=ticket_id,old_status=found["status"])

    elif status.status == "IN_PROGRESS":
        if found["status"] != "OPEN":
            raise HTTPException(status_code=409)
        db.update_status(new_status=status.status,id=ticket_id,old_status=found["status"])
    return db.get_ticket_by_id(ticket_id)

@app.delete("/tickets/{ticket_id}",status_code=204)
def delete_ticket(ticket_id:int):
    found = db.get_ticket_by_id(ticket_id)
    if not found:
        raise HTTPException(status_code=404,detail="Ticket not found")
    if found["status"] != "CLOSED":
        raise HTTPException(status_code=409,detail="must be a closed ticket")
    db.delete_ticket(ticket_id)
    return "Successfully deleted"

@app.get("/tickets/{ticket_id}/status")
def get_history(ticket_id):
    found = db.get_ticket_by_id(ticket_id)
    if not found:
        raise HTTPException(status_code=404,detail="ticket not found")
    return db.get_history_by_id(ticket_id)

    
    


