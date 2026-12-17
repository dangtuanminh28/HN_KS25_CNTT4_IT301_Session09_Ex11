"""Hàng chờ chăm sóc khách hàng Tiki có ưu tiên khách TikiNOW (VIP) nhưng không bỏ quên khách thường."""


from collections import deque

VIP_STREAK = 3

class PriorityDesk:
    """Hai hàng chờ: khách VIP (TikiNOW) và khách thường; VIP được phục vụ trước, nhưng sau 3 khách VIP liên tiếp mà có khách thường đang chờ thì phục vụ một khách thường."""

    def __init__(self):
        self.vip = deque()
        self.normal = deque()
        self.vip_streak = 0

    def add(self, code, is_vip=False):
        """Thêm khách vào cuối hàng tương ứng; mã đã có trong một trong hai hàng thì trả False."""
        if code in self.vip or code in self.normal:
            return False
        
        if is_vip: 
            self.vip.append(code)
        else :
            self.normal.append(code)
        return True

    def serve(self):
        """Mã khách được phục vụ tiếp theo theo quy tắc ưu tiên; cả hai hàng rỗng trả None."""
        if not self.vip and not self.normal:
            return None

        if not self.vip:
            self.vip_streak = 0
            return self.normal.popleft()

        if not self.normal:
            self.vip_streak += 1
            return self.vip.popleft()

        if self.vip_streak >= VIP_STREAK:
            self.vip_streak = 0
            return self.normal.popleft()

        self.vip_streak += 1
        return self.vip.popleft()

    def waiting(self):
        """Bộ (số khách VIP đang chờ, số khách thường đang chờ)."""
        return (len(self.vip), len(self.normal))

def serve_all(desk):
    """List mã khách theo thứ tự được phục vụ cho tới khi hết hàng."""
    result = []
    while True:
        code = desk.serve()
        if code is None:
            break
        result.append(code)
    return result


if __name__ == "__main__":
    desk = PriorityDesk()
    for code in ("T1", "T2"):
        desk.add(code)
    for code in ("V1", "V2", "V3", "V4", "V5"):
        desk.add(code, is_vip=True)
    print("Thêm trùng V2:", desk.add("V2", is_vip=True), "| đang chờ (VIP, thường):", desk.waiting())
    print("Thứ tự phục vụ:", serve_all(desk))
    only_vip = PriorityDesk()
    for k in range(5):
        only_vip.add(f"V{k}", is_vip=True)
    print("Chỉ có VIP:", serve_all(only_vip))