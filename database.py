from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Tạo file database có tên là hotel.db ngay trong thư mục dự án
SQLALCHEMY_DATABASE_URL = "sqlite:///./hotel.db"

# Khởi tạo engine kết nối
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# Tạo Session để tương tác với Database
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class để tạo các Model (Bảng) sau này
Base = declarative_base()