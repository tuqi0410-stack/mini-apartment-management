from sqlalchemy import Column, Integer, BigInteger, String, Float, Boolean, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from ccapp import db, app
from flask_login import UserMixin
from datetime import datetime, date, timedelta


class QuanLy(db.Model, UserMixin):
    maQL = Column(Integer, primary_key=True, autoincrement=True)
    hoTen = Column(String(100), nullable=False)
    tenDangNhap = Column(String(50), nullable=False, unique=True)
    matKhau = Column(String(100), nullable=False)
    thongBaos = relationship('ThongBao', backref='quanLy', lazy=True)

    def get_id(self):
        return str(self.maQL)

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
    chiSoDienCu = Column(Integer, nullable=False)
    chiSoDienMoi = Column(Integer, nullable=False)
    chiSoNuocCu = Column(Integer, nullable=False)
    chiSoNuocMoi = Column(Integer, nullable=False)
    tienPhong = Column(BigInteger, nullable=False)
    tienDien = Column(BigInteger, nullable=False)
    tienNuoc = Column(BigInteger, nullable=False)
    phiDichVu = Column(BigInteger, nullable=False)
    phiPhatSinh = Column(BigInteger, default=0)
    tongTien = Column(BigInteger, nullable=False)
    phiPhat = Column(BigInteger, default=0)
    trangThaiThanhToan = Column(String(20), default='Chưa thanh toán')
    hinhAnhQR = Column(String(500))
    maGiaoDich = Column(String(50))
    ngayLap = Column(Date, nullable=False)
    ngayThanhToan = Column(DateTime)
    phuongThucThanhToan = Column(String(20))


class ThongBao(db.Model):
    maTB = Column(Integer, primary_key=True, autoincrement=True)
    maQL = Column(Integer, ForeignKey(QuanLy.maQL), nullable=False)
    tieuDe = Column(String(150), nullable=False)
    noiDung = Column(String(500), nullable=False)
    loaiTB = Column(String(30), nullable=False)
    ngayTao = Column(DateTime, default=datetime.now)
    trangThaiDoc = Column(Boolean, default=False)


if __name__ == '__main__':
    with app.app_context():
        db.drop_all()
        db.create_all()

        import hashlib

        u = QuanLy(hoTen='Quản lý', tenDangNhap='admin', matKhau=str(hashlib.md5('123456'.encode('utf-8')).hexdigest()))
        qd = QuyDinh(maQD=1, donGiaDien=3500, donGiaNuoc=25000, donGiaPhiDichVu=50000,
                     soNguoiToiDa=4, mucPhiPhatQuaHan=100000, giaThuePhong=4000000)

        c1 = CanHo(maCan='A101', dienTich=25, loaiPhong='Studio', tinhTrang='Đang thuê')
        c2 = CanHo(maCan='A102', dienTich=32, loaiPhong='1PN', tinhTrang='Đang thuê')
        c3 = CanHo(maCan='A103', dienTich=40, loaiPhong='2PN', tinhTrang='Đang thuê')
        c4 = CanHo(maCan='A104', dienTich=28, loaiPhong='Studio', tinhTrang='Đang thuê')
        c5 = CanHo(maCan='A105', dienTich=35, loaiPhong='1PN')

        k1 = KhachThue(hoTen='Nguyễn Văn A', cccd='079200000001', sdt='0901000001')
        k2 = KhachThue(hoTen='Trần Thị B', cccd='079200000002', sdt='0901000002')
        k3 = KhachThue(hoTen='Lê Văn C', cccd='079200000003', sdt='0901000003')
        k4 = KhachThue(hoTen='Phạm Thị D', cccd='079200000004', sdt='0901000004')

        db.session.add_all([u, qd, c1, c2, c3, c4, c5, k1, k2, k3, k4])
        db.session.commit()

        homNay = date.today()
        h1 = HopDong(maCan='A101', maKhach=1, ngayBatDau=homNay - timedelta(days=175), thoiHanThang=6,
                     ngayKetThuc=homNay + timedelta(days=5), soNguoiO=3, tienCoc=4000000, giaThue=4000000)
        h2 = HopDong(maCan='A102', maKhach=2, ngayBatDau=homNay - timedelta(days=160), thoiHanThang=6,
                     ngayKetThuc=homNay + timedelta(days=20), soNguoiO=2, tienCoc=4000000, giaThue=4000000)
        h3 = HopDong(maCan='A103', maKhach=3, ngayBatDau=homNay - timedelta(days=165), thoiHanThang=12,
                     ngayKetThuc=homNay + timedelta(days=200), soNguoiO=4, tienCoc=4000000, giaThue=4000000)
        h4 = HopDong(maCan='A104', maKhach=4, ngayBatDau=homNay - timedelta(days=60), thoiHanThang=12,
                     ngayKetThuc=homNay + timedelta(days=300), soNguoiO=2, tienCoc=4000000, giaThue=4000000)

        db.session.add_all([h1, h2, h3, h4])
        db.session.commit()

        d1 = HoaDon(maHD=1, kyHoaDon=(homNay - timedelta(days=30)).strftime('%Y-%m'),
                    chiSoDienCu=100, chiSoDienMoi=200, chiSoNuocCu=10, chiSoNuocMoi=14,
                    tienPhong=4000000, tienDien=350000, tienNuoc=100000, phiDichVu=150000,
                    tongTien=4600000, trangThaiThanhToan='Đã thanh toán',
                    ngayLap=homNay - timedelta(days=30), ngayThanhToan=datetime.now() - timedelta(days=28),
                    phuongThucThanhToan='Tiền mặt')
        d2 = HoaDon(maHD=2, kyHoaDon=(homNay - timedelta(days=20)).strftime('%Y-%m'),
                    chiSoDienCu=100, chiSoDienMoi=180, chiSoNuocCu=5, chiSoNuocMoi=8,
                    tienPhong=4000000, tienDien=280000, tienNuoc=75000, phiDichVu=100000,
                    tongTien=4455000, phiPhat=100000, ngayLap=homNay - timedelta(days=20))
        tb = ThongBao(maQL=1, tieuDe='Thanh toán thành công', noiDung='Căn hộ A101 đã thanh toán hóa đơn.',
                      loaiTB='Thanh toán', trangThaiDoc=True)

        db.session.add_all([d1, d2, tb])
        db.session.commit()