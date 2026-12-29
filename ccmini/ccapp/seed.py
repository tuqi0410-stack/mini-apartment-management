import hashlib
from ccapp.models import *
from ccapp import db, app

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if NguoiDung.query.count() == 0:
            u = NguoiDung(hoTen='Quản lý', tenDangNhap='admin',
                          matKhau=str(hashlib.md5('123456'.encode('utf-8')).hexdigest()),
                          vaiTro=VaiTroEnum.QUAN_LY)
            chu = NguoiDung(hoTen='Chủ căn hộ', tenDangNhap='chu',
                            matKhau=str(hashlib.md5('123456'.encode('utf-8')).hexdigest()),
                            vaiTro=VaiTroEnum.CHU_CAN_HO)
            qd = QuyDinh(maQD=1, donGiaDien=3500, donGiaNuoc=25000, donGiaPhiDichVu=50000,
                         soNguoiToiDa=4, mucPhiPhatQuaHan=100000, giaThuePhong=4000000)

            c1 = CanHo(maCan='A101', dienTich=25, loaiPhong='Studio', tinhTrang='Đang thuê', chiSoDienHienTai=200, chiSoNuocHienTai=14, hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254608/images1.jpg')
            c2 = CanHo(maCan='A102', dienTich=32, loaiPhong='1PN', tinhTrang='Đang thuê', chiSoDienHienTai=180, chiSoNuocHienTai=8, hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254609/images_11.jpg')
            c3 = CanHo(maCan='A103', dienTich=40, loaiPhong='2PN', tinhTrang='Đang thuê', hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254608/images.jpg')
            c4 = CanHo(maCan='A104', dienTich=28, loaiPhong='Studio', tinhTrang='Đang thuê', hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254608/images_1.jpg')
            c5 = CanHo(maCan='A105', dienTich=35, loaiPhong='1PN', tinhTrang='Đang thuê', chiSoDienHienTai=120, chiSoNuocHienTai=10, hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254608/images_3.jpg')
            c6 = CanHo(maCan='A201', dienTich=28, loaiPhong='Studio', tinhTrang='Đang thuê', chiSoDienHienTai=90, chiSoNuocHienTai=6, hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254608/images_2.jpg')
            c7 = CanHo(maCan='A202', dienTich=30, loaiPhong='Studio', tinhTrang='Đang thuê', chiSoDienHienTai=150, chiSoNuocHienTai=9, hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254608/images_4.jpg')
            c8 = CanHo(maCan='A203', dienTich=35, loaiPhong='1PN', tinhTrang='Trống', hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254608/images_5.jpg')
            c9 = CanHo(maCan='A204', dienTich=35, loaiPhong='1PN', tinhTrang='Trống', hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254607/images_7.jpg')
            c10 = CanHo(maCan='A205', dienTich=40, loaiPhong='1PN', tinhTrang='Trống', hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254607/images_8.jpg')
            c11 = CanHo(maCan='A206', dienTich=45, loaiPhong='1PN', tinhTrang='Trống', hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254607/images_6.jpg')
            c12 = CanHo(maCan='A207', dienTich=50, loaiPhong='1PN', tinhTrang='Trống', hinhAnh='https://res.cloudinary.com/anujmw5x/image/upload/v1797254607/images_9.jpg')

            k1 = KhachThue(hoTen='Nguyễn Văn A', cccd='079200000001', sdt='0901000001')
            k2 = KhachThue(hoTen='Trần Thị B', cccd='079200000002', sdt='0901000002')
            k3 = KhachThue(hoTen='Lê Văn C', cccd='079200000003', sdt='0901000003')
            k4 = KhachThue(hoTen='Phạm Thị D', cccd='079200000004', sdt='0901000004')
            k5 = KhachThue(hoTen='Hoàng Văn E', cccd='079200000005', sdt='0901000005')
            k6 = KhachThue(hoTen='Đỗ Thị F', cccd='079200000006', sdt='0901000006')
            k7 = KhachThue(hoTen='Vũ Minh G', cccd='079200000007', sdt='0901000007')

            db.session.add_all([u, chu, qd, c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12, k1, k2, k3, k4, k5, k6, k7])
            db.session.commit()

            homNay = date.today()
            h1 = HopDong(maCan='A101', maKhach=k1.maKhach, ngayBatDau=homNay - timedelta(days=175), thoiHanThang=6,
                         ngayKetThuc=homNay + timedelta(days=5), soNguoiO=3, tienCoc=4000000, giaThue=4000000)
            h2 = HopDong(maCan='A102', maKhach=k2.maKhach, ngayBatDau=homNay - timedelta(days=160), thoiHanThang=6,
                         ngayKetThuc=homNay + timedelta(days=20), soNguoiO=2, tienCoc=4000000, giaThue=4000000)
            h3 = HopDong(maCan='A103', maKhach=k3.maKhach, ngayBatDau=homNay - timedelta(days=165), thoiHanThang=12,
                         ngayKetThuc=homNay + timedelta(days=200), soNguoiO=4, tienCoc=4000000, giaThue=4000000)
            h4 = HopDong(maCan='A104', maKhach=k4.maKhach, ngayBatDau=homNay - timedelta(days=60), thoiHanThang=12,
                         ngayKetThuc=homNay + timedelta(days=300), soNguoiO=2, tienCoc=4000000, giaThue=4000000)
            h5 = HopDong(maCan='A105', maKhach=k5.maKhach, ngayBatDau=homNay - timedelta(days=177), thoiHanThang=6,
                         ngayKetThuc=homNay + timedelta(days=3), soNguoiO=2, tienCoc=4000000, giaThue=4000000)
            h6 = HopDong(maCan='A201', maKhach=k6.maKhach, ngayBatDau=homNay - timedelta(days=168), thoiHanThang=6,
                         ngayKetThuc=homNay + timedelta(days=12), soNguoiO=1, tienCoc=4000000, giaThue=4000000)
            h7 = HopDong(maCan='A202', maKhach=k7.maKhach, ngayBatDau=homNay - timedelta(days=155), thoiHanThang=6,
                         ngayKetThuc=homNay + timedelta(days=25), soNguoiO=2, tienCoc=4000000, giaThue=4000000)

            db.session.add_all([h1, h2, h3, h4, h5, h6, h7])
            db.session.commit()

            d1 = HoaDon(maHD=h1.maHD, kyHoaDon=(homNay - timedelta(days=30)).strftime('%Y-%m'),
                        tongTien=4600000, trangThaiThanhToan='Đã thanh toán',
                        ngayLap=homNay - timedelta(days=30), ngayThanhToan=datetime.now() - timedelta(days=28),
                        phuongThucThanhToan='Tiền mặt')
            d2 = HoaDon(maHD=h2.maHD, kyHoaDon=(homNay - timedelta(days=20)).strftime('%Y-%m'),
                        tongTien=4555000, ngayLap=homNay - timedelta(days=20))
            tb = ThongBao(maND=u.maND, tieuDe='Thanh toán thành công', noiDung='Căn hộ A101 đã thanh toán hóa đơn.',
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