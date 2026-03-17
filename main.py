from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware # Thêm để kết nối được với Web HTML
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date # Rất quan trọng để API tìm phòng trống không bị lỗi
import models
import schemas
from database import engine, SessionLocal

# 1. Tự động tạo bảng trong DB nếu chưa có
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="API Quản lý Khách sạn Nhóm 11")

# 2. Cấu hình CORS (Mở cửa để file HTML ở máy bạn có thể gọi API này)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. Hàm tạo "phiên làm việc" với Database
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- CÁC ROUTE API ---

@app.get("/")
def read_root():
    return {"message": "Xin chào! API Quản lý khách sạn nhóm 11 đã hoạt động."}

# --- QUẢN LÝ NGƯỜI DÙNG ---

@app.post("/users/", response_model=dict)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    # Bắt lỗi trùng username
    existing_user = db.query(models.User).filter(models.User.username == user.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Tên đăng nhập này đã tồn tại!")
        
    db_user = models.User(
        username=user.username,
        password_hash=user.password, 
        full_name=user.full_name,
        role=user.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return {"message": "Tạo tài khoản thành công!", "user_id": db_user.id}

@app.get("/users/", response_model=list[schemas.UserResponse])
def get_users(db: Session = Depends(get_db)):
    return db.query(models.User).all()

# --- QUẢN LÝ PHÒNG ---

@app.post("/rooms/", response_model=schemas.RoomResponse)
def create_room(room: schemas.RoomCreate, db: Session = Depends(get_db)):
    db_room = db.query(models.Room).filter(models.Room.room_number == room.room_number).first()
    if db_room:
        raise HTTPException(status_code=400, detail="Số phòng này đã tồn tại!")
    
    new_room = models.Room(
        room_number=room.room_number,
        room_type=room.room_type,
        price_per_night=room.price_per_night
    )
    db.add(new_room)
    db.commit()
    db.refresh(new_room)
    return new_room

@app.get("/rooms/", response_model=list[schemas.RoomResponse])
def get_rooms(db: Session = Depends(get_db)):
    return db.query(models.Room).all()

# --- QUẢN LÝ ĐẶT PHÒNG ---

@app.post("/bookings/", response_model=schemas.BookingResponse)
def create_booking(booking: schemas.BookingCreate, db: Session = Depends(get_db)):
    room = db.query(models.Room).filter(models.Room.id == booking.room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Không tìm thấy phòng!")

    delta = booking.check_out_date - booking.check_in_date
    days = delta.days
    if days <= 0:
        raise HTTPException(status_code=400, detail="Ngày trả phòng phải sau ngày nhận phòng!")

    total = days * room.price_per_night

    new_booking = models.Booking(
        user_id=booking.user_id,
        room_id=booking.room_id,
        check_in_date=booking.check_in_date,
        check_out_date=booking.check_out_date,
        total_price=total
    )
    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)
    return new_booking

@app.get("/bookings/", response_model=list[schemas.BookingResponse])
def get_bookings(db: Session = Depends(get_db)):
    return db.query(models.Booking).all()

# --- TÌM PHÒNG TRỐNG & THỐNG KÊ ---

@app.get("/rooms/available/", response_model=list[schemas.RoomResponse])
def get_available_rooms(check_in: date, check_out: date, db: Session = Depends(get_db)):
    # Tìm phòng đã bị đặt
    occupied_rooms = db.query(models.Booking.room_id).filter(
        (models.Booking.check_in_date < check_out) & 
        (models.Booking.check_out_date > check_in)
    ).all()
    
    occupied_room_ids = [r[0] for r in occupied_rooms]

    # Trả về phòng không nằm trong danh sách trên
    return db.query(models.Room).filter(~models.Room.id.in_(occupied_room_ids)).all()

@app.get("/analytics/revenue/")
def get_total_revenue(db: Session = Depends(get_db)):
    total_revenue = db.query(func.sum(models.Booking.total_price)).scalar()
    return {"total_revenue": total_revenue if total_revenue else 0}