import threading
from loguru import logger

TIMEOUT_SECONDS = 10


def notify(title, message, buttons=None, callback=None, timeout=TIMEOUT_SECONDS):
    try:
        from PySide6.QtWidgets import QMessageBox, QApplication
        from PySide6.QtCore import Qt, QThread, QMetaObject, QTimer
    except ImportError:
        logger.warning("PySide6 不可用，无法显示确认框")
        return None

    app = QApplication.instance()
    if app is None:
        return None

    holder = {}
    done = threading.Event()

    def _show():
        try:
            box = QMessageBox(QMessageBox.Icon.Question, title, message)
            box.setWindowFlags(
                box.windowFlags() | Qt.WindowType.WindowStaysOnTopHint
            )
            for b in buttons or []:
                box.addButton(b, QMessageBox.ButtonRole.AcceptRole)

            timer = QTimer(box)
            timer.timeout.connect(box.reject)
            timer.start(timeout * 1000)

            screen = app.primaryScreen()
            if screen:
                geo = screen.availableGeometry()
                box.adjustSize()
                box.move(
                    geo.right() - box.frameGeometry().width() - 15,
                    geo.bottom() - box.frameGeometry().height() - 40,
                )

            box.exec()
            timer.stop()
            clicked = box.clickedButton()
            choice = clicked.text() if clicked else None
            if callback and choice:
                callback(choice)
            return choice
        finally:
            done.set()

    if QThread.currentThread() is app.thread():
        result = _show()
    else:
        QMetaObject.invokeMethod(app, _show, Qt.ConnectionType.BlockingQueuedConnection)
        result = holder.get("value")

    if not done.is_set():
        done.wait(timeout=timeout + 5)
    return result
