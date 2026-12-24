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

        import hashlib

        # u phải đứng trước chu để u có maND = 1 (ThongBao bên dưới gắn với maND = 1)
        u = NguoiDung(hoTen='Quản lý', tenDangNhap='admin',
                      matKhau=str(hashlib.md5('123456'.encode('utf-8')).hexdigest()),
                      vaiTro=VaiTroEnum.QUAN_LY)
        chu = NguoiDung(hoTen='Chủ căn hộ', tenDangNhap='chu',
                        matKhau=str(hashlib.md5('123456'.encode('utf-8')).hexdigest()),
                        vaiTro=VaiTroEnum.CHU_CAN_HO)
        qd = QuyDinh(maQD=1, donGiaDien=3500, donGiaNuoc=25000, donGiaPhiDichVu=50000,
                     soNguoiToiDa=4, mucPhiPhatQuaHan=100000, giaThuePhong=4000000)

        c1 = CanHo(maCan='A101', dienTich=25, loaiPhong='Studio', tinhTrang='Đang thuê', chiSoDienHienTai=200,chiSoNuocHienTai=14,hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254608/images1.jpg')
        c2 = CanHo(maCan='A102', dienTich=32, loaiPhong='1PN', tinhTrang='Đang thuê', chiSoDienHienTai=180,chiSoNuocHienTai=8,hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254609/images_11.jpg')
        c3 = CanHo(maCan='A103', dienTich=40, loaiPhong='2PN', tinhTrang='Đang thuê', hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254608/images.jpg')
        c4 = CanHo(maCan='A104', dienTich=28, loaiPhong='Studio', tinhTrang='Đang thuê', hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254608/images_1.jpg')
        c5 = CanHo(maCan='A105', dienTich=35, loaiPhong='1PN',tinhTrang='Trống', hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254608/images_3.jpg')
        c6 = CanHo(maCan='A201', dienTich=28, loaiPhong='Studio', tinhTrang='Trống', hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254608/images_2.jpg')
        c7 = CanHo(maCan='A202', dienTich=30, loaiPhong='Studio', tinhTrang='Trống', hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254608/images_4.jpg')
        c8 = CanHo(maCan='A203', dienTich=35, loaiPhong='1PN', tinhTrang='Trống', hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254608/images_5.jpg')
        c9 = CanHo(maCan='A204', dienTich=35, loaiPhong='1PN', tinhTrang='Trống', hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254607/images_7.jpg')
        c10 = CanHo(maCan='A205', dienTich=40, loaiPhong='1PN', tinhTrang='Trống', hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254607/images_8.jpg')
        c11 = CanHo(maCan='A206', dienTich=45, loaiPhong='1PN', tinhTrang='Trống', hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254607/images_6.jpg')
        c12 = CanHo(maCan='A207', dienTich=50, loaiPhong='1PN', tinhTrang='Trống', hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254607/images_9.jpg')

        k1 = KhachThue(hoTen='Nguyễn Văn A', cccd='079200000001', sdt='0901000001')
        k2 = KhachThue(hoTen='Trần Thị B', cccd='079200000002', sdt='0901000002')
        k3 = KhachThue(hoTen='Lê Văn C', cccd='079200000003', sdt='0901000003')
        k4 = KhachThue(hoTen='Phạm Thị D', cccd='079200000004', sdt='0901000004')

        db.session.add_all([u, chu, qd, c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12, k1, k2, k3, k4])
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
                    tongTien=4600000, trangThaiThanhToan='Đã thanh toán',
                    ngayLap=homNay - timedelta(days=30), ngayThanhToan=datetime.now() - timedelta(days=28),
                    phuongThucThanhToan='Tiền mặt')
        d2 = HoaDon(maHD=2, kyHoaDon=(homNay - timedelta(days=20)).strftime('%Y-%m'),
                    tongTien=4555000, ngayLap=homNay - timedelta(days=20))
        tb = ThongBao(maND=1, tieuDe='Thanh toán thành công', noiDung='Căn hộ A101 đã thanh toán hóa đơn.',
                      loaiTB='Thanh toán', trangThaiDoc=True)

        db.session.add_all([d1, d2, tb])
        db.session.flush()

        ct_mau = [
            ChiTietHoaDon(maHoaDon=d1.maHoaDon, loaiPhi='Tiền phòng', soLuong=1, donGia=4000000, thanhTien=4000000),
            ChiTietHoaDon(maHoaDon=d1.maHoaDon, loaiPhi='Tiền điện', chiSoCu=100, chiSoMoi=200, soLuong=100,
                          donGia=3500, thanhTien=350000),
            ChiTietHoaDon(maHoaDon=d1.maHoaDon, loaiPhi='Tiền nước', chiSoCu=10, chiSoMoi=14, soLuong=4, donGia=25000,
                          thanhTien=100000),
            ChiTietHoaDon(maHoaDon=d1.maHoaDon, loaiPhi='Phí dịch vụ', soLuong=3, donGia=50000, thanhTien=150000),

            ChiTietHoaDon(maHoaDon=d2.maHoaDon, loaiPhi='Tiền phòng', soLuong=1, donGia=4000000, thanhTien=4000000),
            ChiTietHoaDon(maHoaDon=d2.maHoaDon, loaiPhi='Tiền điện', chiSoCu=100, chiSoMoi=180, soLuong=80, donGia=3500,
                          thanhTien=280000),
            ChiTietHoaDon(maHoaDon=d2.maHoaDon, loaiPhi='Tiền nước', chiSoCu=5, chiSoMoi=8, soLuong=3, donGia=25000,
                          thanhTien=75000),
            ChiTietHoaDon(maHoaDon=d2.maHoaDon, loaiPhi='Phí dịch vụ', soLuong=2, donGia=50000, thanhTien=100000),
            ChiTietHoaDon(maHoaDon=d2.maHoaDon, loaiPhi='Phí phạt quá hạn', soLuong=1, donGia=100000, thanhTien=100000),
        ]
        db.session.add_all(ct_mau)
        db.session.commit()