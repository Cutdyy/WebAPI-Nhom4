from sqlalchemy import Column, Integer, String, Float, ForeignKey, Date # Thêm ForeignKey và Date
from sqlalchemy import Column, Integer, String, Float
from database import Base

# Bảng Người dùng (Nhân viên, Khách)
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    password_hash = Column(String(255))
    full_name = Column(String(100))
    role = Column(String(20), default="guest") # admin, receptionist, guest

# Bảng Phòng
class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    room_number = Column(String(10), unique=True, index=True)
    room_type = Column(String(50))
    price_per_night = Column(Float)
    status = Column(String(20), default="available") # available, occupied
# Bảng Đặt phòng
class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    # Khóa ngoại liên kết với ID của bảng users và rooms
    user_id = Column(Integer, ForeignKey("users.id"))
    room_id = Column(Integer, ForeignKey("rooms.id"))
    
    check_in_date = Column(Date)
    check_out_date = Column(Date)
    total_price = Column(Float)
    status = Column(String(20), default="confirmed") # Trạng thái mặc định là đã xác nhận