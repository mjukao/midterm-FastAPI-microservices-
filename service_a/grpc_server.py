import grpc
import time
from concurrent import futures
from . import user_pb2 as user_pb2
from . import user_pb2_grpc as user_pb2_grpc

# ================================
# Mock Database (จำลองฐานข้อมูล)
# ================================
MOCK_USERS_DB = {
    1: {"name": "กิตติกร ชุ่มรัศมี 305", "email": "kittikol57@gmail.com"},
    2: {"name": "Somsri", "email": "somsri@example.com"},
    3: {"name": "Mana", "email": "mana@example.com"},
}

# ================================
# Service Implementation
# ================================
class UserServiceServicer(user_pb2_grpc.UserServiceServicer):
    def GetUser(self, request, context):
        """
        ฟังก์ชันนี้จะถูกเรียกเมื่อมี gRPC Client เรียก GetUser
        """
        user_id = request.user_id
        print(f"[Service A] Received request for user_id: {user_id}")

        if user_id in MOCK_USERS_DB:
            user = MOCK_USERS_DB[user_id]
            # ส่งข้อมูลกลับตาม format UserResponse ที่ define ไว้ใน proto
            return user_pb2.UserResponse(
                user_id=user_id,
                name=user["name"],
                email=user["email"]
            )
        else:
            # ถ้าไม่เจอ user ให้ส่ง error code NOT_FOUND กลับไป
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details('User not found')
            return user_pb2.UserResponse()

def serve():
    """
    ฟังก์ชันสำหรับ start gRPC server
    """
    # สร้าง gRPC Server
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    
    # ลงทะเบียน Service เข้ากับ Server
    user_pb2_grpc.add_UserServiceServicer_to_server(UserServiceServicer(), server)
    
    # เปิด Port 50051 สำหรับรับ connection
    server.add_insecure_port('[::]:50051')
    server.start()
    print("[Service A] gRPC Server started on port 50051")
    
    # รอจนกว่าจะถูกสั่งปิด
    server.wait_for_termination()

if __name__ == '__main__':
    serve()
