import sys
from decimal import Decimal
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QLineEdit, QLCDNumber, QPushButton, QHBoxLayout, QLabel,
    QFileDialog, QMessageBox
)

import extensionhandler
from cli import evaluate

LCD_DIGITS = 12


def fit_lcd(text: str) -> str:
    precision = LCD_DIGITS
    while len(text) > LCD_DIGITS and precision > 0:
        # The LCD has no plus sign
        text = f"{Decimal(text):.{precision}g}".replace("e+", "e")
        precision -= 1
    return text


class CalculatorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("UltraCalc")
        self.setFixedSize(420, 320)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        self.lcd = QLCDNumber()
        self.lcd.setDigitCount(LCD_DIGITS)
        self.lcd.setSegmentStyle(QLCDNumber.SegmentStyle.Flat)
        self.lcd.setFixedHeight(60)

        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("UltraCalc, try 3 + 4")
        self.input_field.returnPressed.connect(self.calculate)

        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)

        self.btn_add = QPushButton("+")
        self.btn_sub = QPushButton("-")
        self.btn_mul = QPushButton("*")
        self.btn_div = QPushButton("/")
        self.btn_mod = QPushButton("%")

        for btn in [self.btn_add, self.btn_sub, self.btn_mul, self.btn_div, self.btn_mod]:
            btn.setFixedSize(48, 48)
            btn.clicked.connect(self.on_operator_clicked)

        self.btn_equals = QPushButton("=")
        self.btn_equals.setFixedSize(48, 48)
        self.btn_equals.clicked.connect(self.calculate)

        self.btn_clear = QPushButton("C")
        self.btn_clear.setFixedSize(48, 48)
        self.btn_clear.clicked.connect(self.clear_input)

        button_layout.addWidget(self.btn_add)
        button_layout.addWidget(self.btn_sub)
        button_layout.addWidget(self.btn_mul)
        button_layout.addWidget(self.btn_div)
        button_layout.addWidget(self.btn_mod)
        button_layout.addWidget(self.btn_equals)
        button_layout.addWidget(self.btn_clear)

        self.status_label = QLabel("Ready")

        layout.addWidget(self.lcd)
        layout.addWidget(self.input_field)
        layout.addLayout(button_layout)
        layout.addWidget(self.status_label)

        self.create_menu_bar()

    def create_menu_bar(self):
        menubar = self.menuBar()
        file_menu = menubar.addMenu("File")
        exit_action = file_menu.addAction("Exit")
        exit_action.triggered.connect(self.close)

        ext_menu = menubar.addMenu("Extension")
        install_action = ext_menu.addAction("Install...")
        install_action.triggered.connect(self.install_extension)
        list_action = ext_menu.addAction("List")
        list_action.triggered.connect(self.list_extensions)
        self.start_menu = ext_menu.addMenu("Start")
        ext_menu.aboutToShow.connect(self.fill_start_menu)

    def fill_start_menu(self):
        self.start_menu.clear()
        extensions = extensionhandler.list_extensions()
        self.start_menu.setEnabled(bool(extensions))
        for ext in extensions:
            action = self.start_menu.addAction(ext.name)
            action.triggered.connect(lambda checked, name=ext.name: self.start_extension(name))

    def install_extension(self):
        file, _ = QFileDialog.getOpenFileName(
            self, "Install extension", "", "UltraCalc extensions (*.uce *.zip)")
        if not file:
            return
        try:
            ext = extensionhandler.install_extension(file)
            self.status_label.setText(f"Installed {ext.name} v{ext.version}")
        except extensionhandler.ExtensionError as e:
            QMessageBox.warning(self, "Install failed", str(e))

    def list_extensions(self):
        lines = [f"{ext.name} v{ext.version}" for ext in extensionhandler.list_extensions()]
        QMessageBox.information(self, "Extensions", "\n".join(lines) or "No extensions installed.")

    def start_extension(self, name):
        try:
            extensionhandler.start_extension(name)
            self.status_label.setText(f"Started {name}")
        except extensionhandler.ExtensionError as e:
            QMessageBox.warning(self, "Start failed", str(e))

    def on_operator_clicked(self):
        sender = self.sender()
        if sender:
            op = sender.text()
            current_text = self.input_field.text()
            self.input_field.setText(current_text + " " + op + " ")
            self.input_field.setFocus()

    def clear_input(self):
        self.input_field.clear()
        self.lcd.display(0)
        self.status_label.setText("Ready")
        self.input_field.setFocus()

    def calculate(self):
        equation = self.input_field.text().strip()
        if not equation:
            self.status_label.setText("Please enter an equation")
            return

        try:
            result = evaluate(equation)
            self.lcd.display(fit_lcd(result))
            self.status_label.setText(f"Result: {result}")
        except ValueError as e:
            self.lcd.display("")
            self.status_label.setText(f"Error: {e}")


def main():
    if sys.argv[1:2] == [extensionhandler.RUN_FLAG] and len(sys.argv) == 3:
        extensionhandler.run_script(sys.argv[2])
        return

    app = QApplication(sys.argv)
    window = CalculatorApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
