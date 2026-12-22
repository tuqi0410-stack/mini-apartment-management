function payHoaDon(maHoaDon, phuongThuc) {
    let ten = phuongThuc === 'qr' ? 'chuyển khoản QR' : 'tiền mặt';
    if (confirm(`Xác nhận thanh toán hóa đơn bằng ${ten}?`) === true) {
        fetch(`/api/hoa-don/${maHoaDon}/pay`, {
            method: 'post',
            body: JSON.stringify({'phuongThuc': phuongThuc}),
            headers: {'Content-Type': 'application/json'}
        }).then(res => res.json()).then(data => {
            if (data.status === 200)
                location.reload();
            else
                alert(data.err_msg);
        })
    }
}