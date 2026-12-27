import os
import html
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QLabel,
    QTextEdit,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QCheckBox
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QMovie, QFont, QPixmap

class ClankerGUI(QMainWindow):
    # Signals
    message_submitted = Signal(str)
    clear_requested = Signal()
    exit_requested = Signal()
    web_search_toggled = Signal(bool)

    def __init__(self, ai_name="Clanker"):
        super().__init__()
        self.ai_name = ai_name

        # Window setup
        self.setWindowTitle(ai_name)
        self.setGeometry(100, 100, 1000, 950)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(10)

        # Font
        chat_font = QFont("Arial", 16)
        chat_font.setBold(True)

# Mood image / Thinking animation

        self.gif_label = QLabel()
        self.gif_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.gif_label.setMinimumHeight(200)
        self.image_dir = "chatbot/images"
        self.mood_images = {
            "happy": os.path.join(self.image_dir, "happy.png"),
            "excited": os.path.join(self.image_dir, "excited.png"),
            "sad": os.path.join(self.image_dir, "sad.png"),
            "angry": os.path.join(self.image_dir, "angry.png"),
            "confused": os.path.join(self.image_dir, "confused.png"),
            "curious": os.path.join(self.image_dir, "curious.png"),
            "embarrassed": os.path.join(self.image_dir, "embarrassed.png"),
            "neutral": os.path.join(self.image_dir, "neutral.png")
        }
        self.thinking_gif = os.path.join(
            self.image_dir,
            "thinking.gif"
        )
        self.movie = None
        self.pixmap = None
        main_layout.addWidget(self.gif_label)
        self.set_mood("neutral")

# Application styling

        self.setStyleSheet("""
            QMainWindow {
                background-color: #383838;
            }
            QWidget {
                background-color: #383838;
                color: white;
            }
            QTextEdit {
                background-color: #292929;
                color: white;
                border: none;
                padding: 10px;
            }
            QLineEdit {
                background-color: #2E2E2E;
                color: white;
                border: 1px solid #555555;
                padding: 10px;
            }
            QPushButton {
                background-color: #3A3A3A;
                color: white;
                padding: 10px 20px;
                border: 1px solid #555555;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #505050;
            }
            QPushButton:pressed {
                background-color: #222222;
            }
        """)

# Chat log

        self.chat_log = QTextEdit()
        self.chat_log.setReadOnly(True)
        self.chat_log.setFont(chat_font)
        main_layout.addWidget(self.chat_log, stretch=1)

# Status label

        self.status_label = QLabel("")
        self.status_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        main_layout.addWidget(self.status_label)

# Input box

        self.entry = QLineEdit()
        self.entry.setFont(chat_font)
        self.entry.setPlaceholderText("Type your message...")
        main_layout.addWidget(self.entry)

# Buttons and Web Search toggle

        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)

        # Web Search checkbox
        self.web_search_toggle = QCheckBox("Web Search")
        self.web_search_toggle.setChecked(False)
        self.web_search_toggle.setFont(
            QFont("Arial", 12, QFont.Weight.Bold)
        )
        self.web_search_toggle.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.web_search_toggle.setToolTip(
            "Enable or disable web searching for messages."
        )

        self.web_search_toggle.setStyleSheet("""
            QCheckBox {
                color: white;
                spacing: 10px;
                padding: 5px;
            }
            QCheckBox::indicator {
                width: 42px;
                height: 22px;
                border-radius: 11px;
                background-color: #555555;
                border: 1px solid #777777;
            }
            QCheckBox::indicator:checked {
                background-color: #28a745;
                border: 1px solid #28a745;
            }
            QCheckBox::indicator:hover {
                border: 1px solid white;
            }
        """)

        self.web_search_toggle.toggled.connect(
            self.web_search_toggled.emit
        )

        # Existing buttons
        self.send_button = QPushButton("Send")
        self.clear_button = QPushButton("Clear Memory")
        self.exit_button = QPushButton("Exit")

        # Add toggle first
        button_layout.addWidget(self.web_search_toggle)

        # Add existing buttons
        for button in (
            self.send_button,
            self.clear_button,
            self.exit_button
        ):
            button.setFont(chat_font)
            button_layout.addWidget(button)

        main_layout.addLayout(button_layout)

# Signal connections

        self.send_button.clicked.connect(self.send_message)
        self.entry.returnPressed.connect(self.send_message)
        self.clear_button.clicked.connect(
            self.clear_requested.emit
        )
        self.exit_button.clicked.connect(
            self.exit_requested.emit
        )

# Send message

    def send_message(self):
        user_input = self.entry.text().strip()
        if not user_input:
            return
        self.entry.clear()
        self.message_submitted.emit(user_input)

    # Display a message

    def append_message(self, sender, message, role="assistant"):
        colors = {
            "user": "magenta",
            "assistant": "cyan"
        }
        color = colors.get(role, "white")
        safe_sender = html.escape(str(sender))
        safe_message = html.escape(str(message)).replace(
            "\n", "<br>"
        )
        self.chat_log.append(
            f'<span style="color:{color};">'
            f'<b>{safe_sender}:</b> {safe_message}'
            f'</span><br>'
        )
        scrollbar = self.chat_log.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

# Change mood image
    def set_mood(self, mood):
        if self.movie is not None:
            self.movie.stop()
            self.movie = None
        image_path = self.mood_images.get(
            mood,
            self.mood_images["neutral"]
        )
        self.pixmap = QPixmap(image_path)
        if self.pixmap.isNull():
            print(f"Could not load mood image: {image_path}")
            return
        self.gif_label.setMovie(None)
        self.gif_label.setPixmap(
            self.pixmap.scaled(
                self.gif_label.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
        )

    # Display thinking animation

    def set_thinking(self):
        if self.movie is not None:
            self.movie.stop()
        self.movie = QMovie(self.thinking_gif)
        if not self.movie.isValid():
            print("Could not load thinking GIF.")
            return
        self.gif_label.setPixmap(QPixmap())
        self.gif_label.setMovie(self.movie)
        self.movie.start()

# Clear conversation

    def clear_chat(self):
        self.chat_log.clear()


# Disable input during exit

    def disable_input(self):
        self.entry.setEnabled(False)
        self.send_button.setEnabled(False)
        self.clear_button.setEnabled(False)
        self.exit_button.setEnabled(False)
        self.web_search_toggle.setEnabled(False)

# Enable/disable input during AI generation

    def set_busy(self, busy):
        self.entry.setEnabled(not busy)
        self.send_button.setEnabled(not busy)
        self.clear_button.setEnabled(not busy)
        self.exit_button.setEnabled(not busy)
        if busy:
            self.status_label.setText(
                "All those GBs of RAM are getting put to use..."
            )
            self.set_thinking()
        else:
            self.status_label.setText("")
