from sqlalchemy import Column, Integer, BigInteger, String, Float, Boolean, Date, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from ccapp import db, app
from flask_login import UserMixin
from datetime import datetime, date, timedelta
from enum import Enum as RoleEnum

ANH_MAC_DINH = 'https://placehold.co/600x400?text=Can+ho'


class VaiTroEnum(RoleEnum):
    CHU_CAN_HO = 1
    QUAN_LY = 2


class NguoiDung(db.Model, UserMixin):
    maND = Column(Integer, primary_key=True, autoincrement=True)
    hoTen = Column(String(100), nullable=False)
    tenDangNhap = Column(String(50), nullable=False, unique=True)
    matKhau = Column(String(100), nullable=False)
    vaiTro = Column(Enum(VaiTroEnum), default=VaiTroEnum.QUAN_LY)
    thongBaos = relationship('ThongBao', backref='nguoiDung', lazy=True)

    def get_id(self):
        return str(self.maND)

    def __str__(self):
        return self.hoTen


class CanHo(db.Model):
    maCan = Column(String(10), primary_key=True)
    dienTich = Column(Float, nullable=False)
    loaiPhong = Column(String(20), nullable=False)
    tinhTrang = Column(String(20), default='Trống')
    chiSoDienHienTai = Column(Integer, default=0)
    chiSoNuocHienTai = Column(Integer, default=0)
    hopDongs = relationship('HopDong', backref='canHo', lazy=True)
    hinhAnh = Column(String(300), default=ANH_MAC_DINH)

    def __str__(self):
        return self.maCan


class KhachThue(db.Model):
    maKhach = Column(Integer, primary_key=True, autoincrement=True)
    hoTen = Column(String(100), nullable=False)
    cccd = Column(String(12), nullable=False, unique=True)
    sdt = Column(String(15), nullable=False)
    hopDongs = relationship('HopDong', backref='khachThue', lazy=True)

    def __str__(self):
        return self.hoTen


class QuyDinh(db.Model):
    maQD = Column(Integer, primary_key=True, default=1)
    donGiaDien = Column(BigInteger, nullable=False)
    donGiaNuoc = Column(BigInteger, nullable=False)
    donGiaPhiDichVu = Column(BigInteger, nullable=False)
    soNguoiToiDa = Column(Integer, nullable=False)
    mucPhiPhatQuaHan = Column(BigInteger, nullable=False)
    giaThuePhong = Column(BigInteger, nullable=False)

    @classmethod
    def get_instance(cls):
        qd = cls.query.get(1)
        if not qd:
            qd = cls(maQD=1, donGiaDien=3500, donGiaNuoc=25000, donGiaPhiDichVu=50000,
                     soNguoiToiDa=4, mucPhiPhatQuaHan=100000, giaThuePhong=4000000)
            db.session.add(qd)
            db.session.commit()
        return qd


class HopDong(db.Model):
    maHD = Column(Integer, primary_key=True, autoincrement=True)
    maCan = Column(String(10), ForeignKey(CanHo.maCan), nullable=False)
    maKhach = Column(Integer, ForeignKey(KhachThue.maKhach), nullable=False)
    ngayBatDau = Column(Date, nullable=False)
    thoiHanThang = Column(Integer, nullable=False)
    ngayKetThuc = Column(Date, nullable=False)
    soNguoiO = Column(Integer, nullable=False)
    tienCoc = Column(BigInteger, nullable=False)
    giaThue = Column(BigInteger, nullable=False)
    trangThai = Column(String(20), default='Còn hiệu lực')
    hoaDons = relationship('HoaDon', backref='hopDong', lazy=True)


class HoaDon(db.Model):
    maHoaDon = Column(Integer, primary_key=True, autoincrement=True)
    maHD = Column(Integer, ForeignKey(HopDong.maHD), nullable=False)
    kyHoaDon = Column(String(7), nullable=False)
    tongTien = Column(BigInteger, nullable=False, default=0)
    trangThaiThanhToan = Column(String(20), default='Chưa thanh toán')
    hinhAnhQR = Column(String(500))
    maGiaoDich = Column(String(50))
    ngayLap = Column(Date, nullable=False)
    ngayThanhToan = Column(DateTime)
    phuongThucThanhToan = Column(String(20))
    chiTiets = relationship('ChiTietHoaDon', backref='hoaDon', cascade='all, delete-orphan', lazy=True)


class ChiTietHoaDon(db.Model):
    maCT = Column(Integer, primary_key=True, autoincrement=True)
    maHoaDon = Column(Integer, ForeignKey(HoaDon.maHoaDon), nullable=False)
    loaiPhi = Column(String(50), nullable=False)
    chiSoCu = Column(Integer, default=0)
    chiSoMoi = Column(Integer, default=0)
    soLuong = Column(Integer, nullable=False, default=1)
    donGia = Column(BigInteger, nullable=False)
    thanhTien = Column(BigInteger, nullable=False)


class ThongBao(db.Model):
    maTB = Column(Integer, primary_key=True, autoincrement=True)
    maND = Column(Integer, ForeignKey(NguoiDung.maND), nullable=False)
    tieuDe = Column(String(150), nullable=False)
    noiDung = Column(String(500), nullable=False)
    loaiTB = Column(String(30), nullable=False)
    ngayTao = Column(DateTime, default=datetime.now)
    trangThaiDoc = Column(Boolean, default=False)


if __name__ == '__main__':
    with app.app_context():
        db.drop_all()
        db.create_all()
