ชื่อโปรเจ็ค: Kittikorn_305_grpc_rest_microservices

1. ภาพรวมระบบ
=========================================================
ระบบนี้เป็น Microservices Architecture ประกอบด้วย 3 Services ทำงานร่วมกัน:
- Service A (User Service): เป็น gRPC Server ให้บริการข้อมูล User จาก Mock Database
- Service B (API Gateway): รับ HTTP Request จากภายนอก, เรียกข้อมูลจาก Service A (gRPC), และส่ง Log ไป Service C (REST)
- Service C (Logging Service): รับและเก็บ Log การใช้งานระบบไว้ใน Memory

2. Project Tree
=========================================================
g:\univer 3\2\10301347\midterm kittikorn 305\
├─ requirements.txt          # Library ที่ต้องใช้ (FastAPI, gRPC, etc.)
├─ readme.txt               # ไฟล์อธิบายโปรเจ็คนี้
├─ docker-compose.yml       # Config สำหรับรันระบบด้วย Docker
├─ service_a/               # Service A: User Provider
│  ├─ grpc_server.py        # Logic ของ gRPC Server
│  ├─ main.py               # Main Entry point (FastAPI + gRPC Thread)
│  └─ proto/
│     └─ user.proto         # Protobuf definition
├─ service_b/               # Service B: API Gateway
│  ├─ grpc_client.py        # Wrapper สำหรับเรียก gRPC Service A
│  ├─ main.py               # FastAPI Entry point
│  └─ proto/
│     └─ user.proto         # Protobuf definition (copy จาก A)
└─ service_c/               # Service C: Logging Service
   ├─ main.py               # FastAPI Entry point
   └─ proto/
      └─ user.proto         # Protobuf definition (มีไว้ตาม structure requirement)

3. Service Interaction (ใครเรียกใคร)
=========================================================
Client (Browser/Postman) -> HTTP GET -> Service B (/api/user/{id})
Service B -> gRPC (Port 50051) -> Service A (GetUser)
Service A -> Response -> Service B
Service B -> HTTP POST -> Service C (/logs)
Service B -> HTTP Response -> Client

4. ลำดับการทำงาน (Step-by-Step)
=========================================================
1. User เรียก API ไปที่ http://localhost:8002/api/user/1
2. Service B รับ Request
3. Service B ใช้ gRPC Client เชื่อมต่อไป Service A เพื่อขอข้อมูล ID 1
4. Service A ค้นหาใน Dictionary, เจอว่า ID 1 คือ "Somchai", ส่ง JSON กลับมา
5. Service B ได้รับข้อมูล User
6. Service B ส่ง HTTP POST ไปที่ Service C เพื่อบันทึก Log ว่ามีการเข้าดู User 1
7. Service C บันทึก Log ลง Memory array
8. Service B ส่งข้อมูล User กลับไปให้ User ที่หน้าเว็บ

5. วิธีรันด้วย Docker Compose
=========================================================
1. เปิด Terminal (Powershell หรือ CMD) ไปที่ Folder โปรเจ็ค
2. รันคำสั่ง:
   docker compose up --build

   (คำสั่งนี้จะ build image, install services, generate gRPC code, และ start server ทั้งหมด)
3. รอจนกว่าจะขึ้น log ว่า server started complete

6. ผลลัพธ์ที่ควรได้หลังรัน
=========================================================
- Container 3 ตัว (service_a, service_b, service_c) รันอยู่ (สีเขียวใน Docker Desktop)
- ไม่มี Error แดงๆ ใน Terminal (อาจมี warning บ้างเรื่อง version แต่ต้องไม่มี error หนัก)

7. ตัวอย่าง URL ที่ใช้ทดสอบ
=========================================================
1. เช็ค Health Check ของ Service A:
   URL: http://localhost:8001/health
   Response: {"status": "ok", "service": "Service A (User Provider)"}

2. เช็ค Health Check ของ Service B:
   URL: http://localhost:8002/health
   Response: {"status": "ok", "service": "Service B (API Gateway)"}

3. เช็ค Health Check ของ Service C:
   URL: http://localhost:8003/health
   Response: {"status": "ok", "service": "Service C (Logging)"}

4. **ทดสอบระบบหลัก (Flow เต็ม)** ดึงข้อมูล User ID 1:
   URL: http://localhost:8002/api/user/1
   Response: {"user_id": 1, "name": "กิตติกร ชุ่มรัศมี 305", "email": "kittikol57@gmail.com"}

5. **ทดสอบระบบหลัก (Flow เต็ม)** ดึงข้อมูล User ID ที่ไม่มีจริง (Test Error):
   URL: http://localhost:8002/api/user/999
   Response: {"detail": "User not found"} (Code 404)

6. เช็คดู Log ที่ Service C เก็บไว้:
   URL: http://localhost:8003/logs
   Response: { "total": ..., "logs": [ ... ] }
