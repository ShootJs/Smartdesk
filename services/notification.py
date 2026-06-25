from typing import Optional


class NotificationService:
    def notify(self, title: str, message: str):
        pass

    def notify_success(self, message: str):
        self.notify("成功", message)

    def notify_error(self, message: str):
        self.notify("错误", message)
