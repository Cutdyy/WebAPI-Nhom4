from pydantic import BaseModel
from datetime import date
from pydantic import BaseModel

# Lớp này hứng dữ liệu từ trình duyệt/ứng dụng gửi lên
class UserCreate(BaseModel):
    username: str
    password: str
    full_name: str
    role: str = "guest" # Mặc định nếu không truyền thì sẽ là khách (guest)
# Lớp này dùng để lọc dữ liệu trả về (Giấu password đi)
class UserResponse(BaseModel):
    id: int
    username: str
    full_name: str
    role: str

    class Config:
        from_attributes = True # Giúp Pydantic tự động đọc dữ liệu từ SQLAlchemy
# --- KHUÔN MẪU CHO BẢNG PHÒNG (ROOMS) ---

# Dữ liệu yêu cầu khi tạo phòng mới
class RoomCreate(BaseModel):
    room_number: str
    room_type: str
    price_per_night: float

# Dữ liệu trả về khi xem danh sách phòng
class RoomResponse(BaseModel):
    id: int
    room_number: str
    room_type: str
    price_per_night: float
    status: str

    class Config:
        from_attributes = True
# Dữ liệu khách gửi lên để đặt phòng (Không có total_price vì hệ thống sẽ tự tính)
class BookingCreate(BaseModel):
    user_id: int
    room_id: int
    check_in_date: date
    check_out_date: date

# Dữ liệu trả về khi xem đơn đặt phòng
class BookingResponse(BaseModel):
    id: int
    user_id: int
    room_id: int
    check_in_date: date
    check_out_date: date
    total_price: float
    status: str

    class Config:
        from_attributes = True