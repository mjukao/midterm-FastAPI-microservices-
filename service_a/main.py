import threading
import uvicorn
from fastapi import FastAPI
from .grpc_server import serve as start_grpc_server

# สร้าง FastAPI app
app = FastAPI()

@app.on_event("startup")
def startup_event():
    """
    เมื่อ FastAPI เริ่มทำงาน ให้ start gRPC Server แยก Thread
    """
    print("[Service A] Starting gRPC Server in background...")
    grpc_thread = threading.Thread(target=start_grpc_server)
    grpc_thread.daemon = True
    grpc_thread.start()

@app.get("/health")
def health_check():
    """
    REST Endpoint สำหรับเช็คสถานะ Service (Health Check)
    """
    return {"status": "ok", "service": "Service A (User Provider)"}

# ไม่จำเป็นต้องมี if __name__ == "__main__" แล้ว เพราะจะรันผ่าน uvicorn command
