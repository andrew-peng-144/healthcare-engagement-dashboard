from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from datetime import datetime
import uvicorn
import sqlite3
import time
import logging

app = FastAPI()
logging.basicConfig(level=logging.INFO)

@app.get("/physicians")
async def list_physicians(state: str | None = None, specialty: str | None = None):
    conn = sqlite3.connect("dashboard.db")
    conn.row_factory = sqlite3.Row  # get result as dict instead of tuple
    cur = conn.cursor()
    query = "SELECT * FROM physicians WHERE 1=1"
    params = []
    if state is not None:
        query += " AND state = ?"
        params.append(state)
    if specialty is not None:
        query += " AND specialty = ?"
        params.append(specialty)
    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()
    return {"physicians": rows}

@app.get("/messages")
async def list_messages(physician_id: str | None = None, date_start: datetime | None = None, date_end: datetime | None = None):
    conn = sqlite3.connect("dashboard.db")
    conn.row_factory = sqlite3.Row  # get result as dict instead of tuple
    cur = conn.cursor()
    query = "SELECT * FROM messages WHERE 1=1"
    params = []
    if physician_id is not None and physician_id !="":
        query += " AND physician_id = ?"
        params.append(physician_id)

    if date_start and date_end:
        query += " AND timestamp BETWEEN ? AND ?"
        params += [date_start, date_end]
    elif date_start:
        query += " AND timestamp >= ?"
        params.append(date_start)
    elif date_end:
        query += " AND timestamp <= ?"
        params.append(date_end)

    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()
    return {"messages": rows}

@app.post("/classify/{message_id}")
async def classify(message_id: int):
    conn = sqlite3.connect("dashboard.db")
    conn.row_factory = sqlite3.Row  # get result as dict instead of tuple
    cur = conn.cursor()
    query = "SELECT id,message_text FROM messages WHERE id = ?"
    cur.execute(query, (message_id,))
    rows = cur.fetchone()

    if rows is not None: # if message id exists
        message_text = rows['message_text']
        # get keywords
        query = """
        SELECT keyword, c.id, c.name, c.action, c.requires_append
        FROM compliance_policies_keywords ck
        JOIN compliance_policies c ON ck.compliance_policy_id = c.id
        WHERE ? LIKE CONCAT('%', keyword, '%');
        """
        cur.execute(query, (message_text,))
        rows = cur.fetchall()

        # get classification and update data.
        compliance_policy_id = ""
        compliance_policy_name = ""
        if rows:
            compliance_policy_id = rows[0]['id']
            compliance_policy_name = rows[0]['name']
            info = f"Matching compliance policy found: {compliance_policy_id}"
        else:
            compliance_policy_id = "None"
            info = f"Matching compliance policy not found for message {message_id}. Setting as 'None'."
        query = """
        UPDATE messages
        SET compliance_policy_id = ?
        WHERE id = ?
        """
        cur.execute(query, (compliance_policy_id, message_id))
        conn.commit()
        matched_keywords = [row['keyword'] for row in rows]
        return {
            "compliance_policy_id": compliance_policy_id,
            "compliance_policy_name": compliance_policy_name,
            "keywords_matched": matched_keywords,
            "info": info
        }
    else:
        return {"message":f"Message {message_id} not found."}



@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.perf_counter()
    response = await call_next(request)
    process_time = time.perf_counter() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    logging.info(f"Process time: {(process_time*1000):.3f}ms")
    return response

# To test backend locally.
if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)


# Serve the frontend static files.
app.mount("/", StaticFiles(directory="frontend_dist", html=True), name="frontend")