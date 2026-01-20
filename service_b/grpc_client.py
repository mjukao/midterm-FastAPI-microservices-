import grpc
import os
from . import user_pb2 as user_pb2
from . import user_pb2_grpc as user_pb2_grpc

# อ่านค่า Host/Port จาก Environment Variable (กำหนดใน docker-compose)
SERVICE_A_HOST = os.getenv("SERVICE_A_HOST", "localhost")
SERVICE_A_PORT = os.getenv("SERVICE_A_PORT", "50051")

class UserClient:
    def __init__(self):
        # สร้าง channel เชื่อมต่อไปยัง Service A
        target = f"{SERVICE_A_HOST}:{SERVICE_A_PORT}"
        self.channel = grpc.insecure_channel(target)
        self.stub = user_pb2_grpc.UserServiceStub(self.channel)
        print(f"[Service B] Connecting to gRPC Service A at {target}")

    def get_user(self, user_id: int):
        """
        เรียก method GetUser ของ Service A ผ่าน gRPC
        """
        try:
            # สร้าง request object
            request = user_pb2.UserRequest(user_id=user_id)
            
            # เรียก Remote Procedure Call
            response = self.stub.GetUser(request)
            
            # แปลง protobuf response เป็น dictionary ปกติ
            return {
                "user_id": response.user_id,
                "name": response.name,
                "email": response.email
            }
        except grpc.RpcError as e:
            # Handle gRPC error และส่งกลับให้ caller ไปจัดการต่อ
            print(f"[Service B] gRPC Error: {e.code()} - {e.details()}")
            # เราจะ raise exception หรือ return None ก็ได้ แต่เพื่อให้ง่ายต่อการ handle ใน FastAPI
            # เราจะ return None ถ้าเป็น NOT_FOUND หรือ raise e ถ้าเป็น error อื่น
            if e.code() == grpc.StatusCode.NOT_FOUND:
                return None
            raise e
