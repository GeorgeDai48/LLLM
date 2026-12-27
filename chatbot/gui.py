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
    QHBoxLayout
)

from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QMovie, QFont, QPixmap


class ClankerGUI(QMainWindow):

    # Signals for communicating with the main program
    message_submitted = Signal(str)
    clear_requested = Signal()
    exit_requested = Signal()

    def __init__(self, ai_name="Clanker"):
        super().__init__()

        self.ai_name = ai_name

        # Window setup
        self.setWindowTitle(ai_name)
        self.setGeometry(100, 100, 1000, 950)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        # Font
        chat_font = QFont("Arial", 16)
        chat_font.setBold(True)

        # Animated GIF
        self.gif_label = QLabel()
        self.gif_label.setAlignment(Qt.AlignmentFlag.AlignCenter)


        # Image directory
        self.image_dir = "chatbot/images"
        # Mood image paths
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
        # Thinking animation
        self.thinking_gif = os.path.join(
            self.image_dir,
            "thinking.gif"
        )
        # Keep references to active image objects
        self.movie = None
        self.pixmap = None
        # Start with the neutral mood
        self.set_mood("neutral")


        main_layout.addWidget(self.gif_label)

        # Chat log
        self.chat_log = QTextEdit()
        self.chat_log.setReadOnly(True)
        self.chat_log.setFont(chat_font)

        main_layout.addWidget(self.chat_log, stretch=1)

        # Status label
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        main_layout.addWidget(self.status_label)

        # Input box
        self.entry = QLineEdit()
        self.entry.setFont(chat_font)
        self.entry.setPlaceholderText("Type your message...")

        main_layout.addWidget(self.entry)

        # Buttons
        button_layout = QHBoxLayout()

        self.send_button = QPushButton("Send")
        self.clear_button = QPushButton("Clear Memory")
        self.exit_button = QPushButton("Exit")

        for button in (
            self.send_button,
            self.clear_button,
            self.exit_button
        ):
            button.setFont(chat_font)
            button_layout.addWidget(button)

        main_layout.addLayout(button_layout)

        # Connections
        self.send_button.clicked.connect(self.send_message)
        self.entry.returnPressed.connect(self.send_message)

        self.clear_button.clicked.connect(
            self.clear_requested.emit
        )

        self.exit_button.clicked.connect(
            self.exit_requested.emit
        )

        # Styling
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
        safe_message = html.escape(str(message)).replace("\n", "<br>")

        self.chat_log.append(
            f'<span style="color:{color};">'
            f'<b>{safe_sender}:</b> {safe_message}'
            f'</span><br>'
        )

        # Automatically scroll to bottom
        scrollbar = self.chat_log.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    # Change mood image
    def set_mood(self, mood):

        # Stop any currently playing GIF
        if self.movie is not None:
            self.movie.stop()
            self.movie = None
        #self.gif_label.setMovie(None)
        #self.gif_label.clear()
        
        # Find the appropriate image
        image_path = self.mood_images.get(
            mood,
            self.mood_images["neutral"]
        )

        # Load PNG image
        self.pixmap = QPixmap(image_path)

        if self.pixmap.isNull():
            print(f"Could not load mood image: {image_path}")
            return

        # Display image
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

        # Stop any currently playing GIF
        if self.movie is not None:
            self.movie.stop()

        # Load thinking GIF
        self.movie = QMovie(self.thinking_gif)

        if not self.movie.isValid():
            print("Could not load thinking GIF.")
            return

        # Display and start animation
        self.gif_label.setPixmap(QPixmap())
        self.gif_label.setMovie(self.movie)
        self.movie.start()


    # Clear displayed conversation
    def clear_chat(self):
        self.chat_log.clear()

    # Disable input during exit
    def disable_input(self):
        self.entry.setEnabled(False)
        self.send_button.setEnabled(False)
        self.clear_button.setEnabled(False)
        self.exit_button.setEnabled(False)

    # Enable/disable input during AI generation
    def set_busy(self, busy):

        self.entry.setEnabled(not busy)
        self.send_button.setEnabled(not busy)
        self.clear_button.setEnabled(not busy)
        self.exit_button.setEnabled(not busy)

        if busy:
            self.status_label.setText("All those GBs of RAM are getting put to use...")
            self.set_thinking()
        else:
            self.status_label.setText("")
