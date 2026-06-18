import sys
from PyQt5.QtWidgets import QApplication
from ui.login import LoginScreen
from ui.main_window import MainWindow
from utils.tracker import BehaviorTracker

class AppController:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setStyle('Fusion')
        
        self.login_screen = LoginScreen(self.show_main_window)
        self.main_window = None
        self.tracker = None

    def start(self):
        self.login_screen.show()
        exit_code = self.app.exec_()
        if self.tracker:
            self.tracker.stop()
        sys.exit(exit_code)

    def show_main_window(self, username):
        self.login_screen.close()
        
        # Start tracking bound to this user
        self.tracker = BehaviorTracker(student_id=username)
        self.tracker.start()
        
        self.main_window = MainWindow(username, tracker=self.tracker)
        self.main_window.show()

if __name__ == "__main__":
    controller = AppController()
    controller.start()
