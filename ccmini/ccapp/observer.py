
from abc import ABC, abstractmethod


class IObserver(ABC):
    @abstractmethod
    def capNhat(self, su_kien):
        pass


class ISubject(ABC):
    def __init__(self):
        self._observers = []

    def dangKyObserver(self, observer):
        if observer not in self._observers:
            self._observers.append(observer)

    def huyObserver(self, observer):
        if observer in self._observers:
            self._observers.remove(observer)

    def thongBaoSuKien(self, su_kien):
        for ob in self._observers:
            ob.capNhat(su_kien)


class NguoiDungObserver(IObserver):
    def __init__(self, ma_nd):
        self.ma_nd = ma_nd

    def capNhat(self, su_kien):
        from ccapp import db
        from ccapp.models import ThongBao
        db.session.add(ThongBao(maND=self.ma_nd,
                                tieuDe=su_kien['tieuDe'],
                                noiDung=su_kien['noiDung'],
                                loaiTB=su_kien['loaiTB']))


class HoaDonSubject(ISubject):

    def phatSuKienThanhToan(self, hoa_don, phuong_thuc):
        self.thongBaoSuKien({
            'tieuDe': 'Hóa đơn đã thanh toán',
            'noiDung': f'Hóa đơn HDN{hoa_don.maHoaDon:03d} (căn {hoa_don.hopDong.maCan}, '
                       f'kỳ {hoa_don.kyHoaDon}) đã được thanh toán bằng {phuong_thuc}.',
            'loaiTB': 'Thanh toán'
        })
