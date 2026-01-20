import os
import requests
from fastapi import FastAPI, HTTPException
from .grpc_client import UserClient

app = FastAPI()

# URL ของ Service C (Logging) จาก Environment
SERVICE_C_URL = os.getenv("SERVICE_C_URL", "http://localhost:8003")

# สร้าง gRPC Client instance
# หมายเหตุ: ควรระวังเรื่อง connection management ใน production จริง
# แต่สำหรับโจทย์นี้ global instance ก็เพียงพอ
grpc_client = UserClient()

def log_access(user_id: int, status: str):
    """
    ฟังก์ชันสำหรับส่ง Log ไปยัง Service C ผ่าน REST API
    """
    try:
        log_data = {
            "service": "Service B",
            "action": f"View User {user_id}",
            "status": status
        }
        # Fire and forget (หรือรอ response ก็ได้)
        item = requests.post(f"{SERVICE_C_URL}/logs", json=log_data)
        print(f"[Service B] Sent log to Service C: {item.status_code}")
    except Exception as e:
        print(f"[Service B] Failed to send log: {e}")

@app.get("/api/user/{user_id}")
def get_user_profile(user_id: int):
    """
    Endpoint หลัก: รับ User ID -> เรียก gRPC User Service -> ส่ง Log -> ตอบกลับ
    """
    print(f"[Service B] Incoming request for user_id: {user_id}")
    
    # 1. เรียก Service A (gRPC)
    try:
        user_data = grpc_client.get_user(user_id)
    except Exception as e:
        # กรณี gRPC ล่มหรือ error อื่นๆ
        log_access(user_id, "ERROR_GRPC_FAIL")
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")

    if not user_data:
        # กรณีไม่เจอ User (Service A return NOT_FOUND -> None)
        log_access(user_id, "NOT_FOUND")
        raise HTTPException(status_code=404, detail="User not found")

    # 2. ส่ง Log ไป Service C (Success)
    log_access(user_id, "SUCCESS")

    # 3. ตอบกลับ Client
    return user_data

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "Service B (API Gateway)"}
