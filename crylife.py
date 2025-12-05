#!/usr/bin/env python3
import sys
from PyQt5.QtWidgets import (
    QApplication,
    QWidget,
    QMainWindow,
    QPushButton,
    QSlider,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
)
from PyQt5.QtCore import Qt, QTimer, QSize
from PyQt5.QtGui import QFont, QFontMetrics, QPainter, QColor

FILL_STRING = "CRYLIFE"   # repeated to fill background


def char_for_change_count(count: int) -> str:
    '''
    Maps change counts to characters:
        0 -> space
        1 -> A
        2 -> B
        ...
        26 -> Z
        27 -> space (wrap)
        28 -> A
    '''
    if count <= 0:
        return " "
    n = count % 27
    if n == 0:
        return " "
    return chr(ord("A") + n - 1)


class AsciiGridWidget(QWidget):
    def __init__(self, rows: int, cols: int, parent=None):
        super().__init__(parent)
        self.rows = rows
        self.cols = cols

        self.font = QFont("Monospace", 14)
        self.font.setStyleHint(QFont.TypeWriter)
        self.fm = QFontMetrics(self.font)

        self.cell_w = self.fm.horizontalAdvance("M")
        self.cell_h = self.fm.height()

        self.chars = [[ " " for _ in range(cols)] for _ in range(rows)]
        self.change_counts = [[0 for _ in range(cols)] for _ in range(rows)]

        self._mouse_down = False

        self.initialize_grid()
        self.setMouseTracking(True)

    def sizeHint(self) -> QSize:
        return QSize(self.cols * self.cell_w, self.rows * self.cell_h)

    
    # RESET / INITIALIZE
    
    def initialize_grid(self):
        '''
        Reset grid to background text.
        All cells become dead (chars != ' ').
        Change counters reset.
        '''
        total = self.rows * self.cols
        for i in range(total):
            r = i // self.cols
            c = i % self.cols
            ch = FILL_STRING[i % len(FILL_STRING)]
            self.chars[r][c] = ch
            self.change_counts[r][c] = 0

        self.update()

    
    # PAINTING
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(0, 0, 0))  # black
        painter.setFont(self.font)
        painter.setPen(QColor(255, 255, 255))  # white

        for r in range(self.rows):
            for c in range(self.cols):
                ch = self.chars[r][c]
                x = c * self.cell_w
                y = (r + 1) * self.cell_h - self.fm.descent()
                painter.drawText(x, y, ch)

    
    # MOUSE INPUT (erase tool)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._mouse_down = True
            self.erase_at(event.pos())

    def mouseMoveEvent(self, event):
        if self._mouse_down:
            self.erase_at(event.pos())

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._mouse_down = False

    def erase_at(self, pos):
        c = pos.x() // self.cell_w
        r = pos.y() // self.cell_h
        if 0 <= r < self.rows and 0 <= c < self.cols:
            self.chars[r][c] = " "           # alive cell
            self.change_counts[r][c] = 0     # reset history
            self.update()

    
    # GAME OF LIFE LOGIC
    
    def step_life(self):
        # alive <=> char == space
        alive = [
            [(self.chars[r][c] == " ") for c in range(self.cols)]
            for r in range(self.rows)
        ]

        new_alive = [[False]*self.cols for _ in range(self.rows)]

        def neighbors(r, c):
            cnt = 0
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0:
                        continue
                    rr = r + dr
                    cc = c + dc
                    if 0 <= rr < self.rows and 0 <= cc < self.cols:
                        if alive[rr][cc]:
                            cnt += 1
            return cnt

        # Compute next state
        for r in range(self.rows):
            for c in range(self.cols):
                n = neighbors(r, c)
                if alive[r][c]:
                    new_alive[r][c] = (n == 2 or n == 3)
                else:
                    new_alive[r][c] = (n == 3)

        # Apply character changes for state flips
        for r in range(self.rows):
            for c in range(self.cols):
                if new_alive[r][c] != alive[r][c]:
                    # State flipped -> bump counter and update char
                    self.change_counts[r][c] += 1
                    self.chars[r][c] = char_for_change_count(
                        self.change_counts[r][c]
                    )
                else:
                    # Remain alive -> keep space
                    # Remain dead -> keep existing letter
                    pass

        self.update()



# MAIN WINDOW + UI

class MainWindow(QMainWindow):
    def __init__(self, rows: int, cols: int, parent=None):
        super().__init__(parent)
        self.setWindowTitle("crylife")

        self.grid = AsciiGridWidget(rows, cols, self)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.step)

        self.generation = 0

        # UI elements
        self.start_button = QPushButton("Start")
        self.stop_button = QPushButton("Stop")
        self.reset_button = QPushButton("Reset")

        self.start_button.clicked.connect(self.start)
        self.stop_button.clicked.connect(self.stop)
        self.reset_button.clicked.connect(self.reset)

        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setMinimum(1)
        self.speed_slider.setMaximum(100)
        self.speed_slider.setValue(50)
        self.speed_slider.valueChanged.connect(self.update_speed)

        self.gen_label = JLabel = QLabel("Generation: 0")

        # Layout setup
        main_widget = QWidget()
        layout = QHBoxLayout(main_widget)
        layout.addWidget(self.grid, stretch=1)

        side = QVBoxLayout()
        side.addWidget(QLabel("Speed"))
        side.addWidget(self.speed_slider)
        side.addWidget(self.start_button)
        side.addWidget(self.stop_button)
        side.addWidget(self.reset_button)
        side.addWidget(self.gen_label)
        side.addStretch()

        layout.addLayout(side)
        self.setCentralWidget(main_widget)

        self.setStyleSheet("background-color: black; color: white;")
        self.update_speed(self.speed_slider.value())

    # --------------------------------------------------------

    def update_speed(self, value):
        '''
        Slider 1-100 -> interval 1000ms->50ms
        '''
        min_ms = 50
        max_ms = 1000
        t = (value - 1) / 99.0
        interval = int(max_ms - t * (max_ms - min_ms))
        self.timer.setInterval(interval)

    def start(self):
        if not self.timer.isActive():
            self.timer.start()

    def stop(self):
        if self.timer.isActive():
            self.timer.stop()

    def reset(self):
        self.stop()
        self.generation = 0
        self.gen_label.setText("Generation: 0")
        self.grid.initialize_grid()

    def step(self):
        self.grid.step_life()
        self.generation += 1
        self.gen_label.setText(f"Generation: {self.generation}")



# ENTRY POINT

def parse_args():
    # Default values
    c = 80
    r = 80

    # If exactly 3 args provided, try to parse them
    if len(sys.argv) == 3:
        try:
            c = int(sys.argv[1])
            r = int(sys.argv[2])
        except ValueError:
            print("cols and rows must be integers")
            sys.exit(1)
    else:
        print("Usage: crylife.py <cols> <rows>  — using defaults 80x80")

    return c, r


def main():
    cols, rows = parse_args()
    app = QApplication(sys.argv)
    win = MainWindow(rows, cols)
    win.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
