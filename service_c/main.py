from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
import datetime

app = FastAPI()

# ================================
# In-Memory Storage
# ================================
LOGS_DB = []

class LogEntry(BaseModel):
    service: str
    action: str
    status: str

@app.post("/logs")
def create_log(entry: LogEntry):
    """
    รับ Log ใหม่และบันทึกลง Memory
    """
    # Pydantic v2 compatible
    try:
        log_record = entry.model_dump()
    except AttributeError:
        # Fallback for Pydantic v1 just in case
        log_record = entry.dict()

    log_record["timestamp"] = datetime.datetime.now().isoformat()
    
    LOGS_DB.append(log_record)
    print(f"[Service C] Log received: {log_record}")
    
    return {"status": "recorded", "count": len(LOGS_DB)}

@app.get("/logs")
def get_logs():
    """
    ดึง Log ทั้งหมด
    """
    return {"total": len(LOGS_DB), "logs": LOGS_DB}

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "Service C (Logging)"}
