from PySide6.QtWidgets import QMainWindow, QVBoxLayout, QHBoxLayout, QPushButton, QWidget, QFrame, QGridLayout, QLabel
from PySide6.QtCore import Qt, QSize, QPropertyAnimation, QPoint, QEasingCurve
from PySide6.QtGui import QColor, QCursor, QIcon
import random
import sys

class DashboardPage(QMainWindow):
    def __init__(self):
        super(DashboardPage, self).__init__()

        self.setWindowTitle("Dashboard")
        self.setGeometry(100, 100, 800, 600)  # Window size

        # Load external stylesheet
        self.load_stylesheet()

        # Create central widget and layout
        central_widget = QWidget(self)
        central_layout = QHBoxLayout(central_widget)

        # Create left side pane with buttons
        self.left_pane = QFrame(self)
        self.left_pane.setFrameShape(QFrame.StyledPanel)
        self.left_pane.setMaximumWidth(150)  # Fixed width for the left pane
        self.left_pane.setObjectName("left_pane")

        left_layout = QVBoxLayout(self.left_pane)
        left_layout.setSpacing(20)

        # Add funky 3D buttons to the left pane
        self.user_info_button = self.create_3d_button("User Info", "user_icon.png")
        self.button2 = self.create_3d_button("Button 2", "button2_icon.png")
        self.button3 = self.create_3d_button("Button 3", "button3_icon.png")
        self.button4 = self.create_3d_button("Button 4", "button4_icon.png")

        # Add buttons to layout
        left_layout.addWidget(self.user_info_button)
        left_layout.addWidget(self.button2)
        left_layout.addWidget(self.button3)
        left_layout.addWidget(self.button4)

        # Create the right side content area (project thumbnails)
        self.right_pane = QWidget(self)
        self.right_pane.setStyleSheet("background-color: #ffffff;")

        right_layout = QGridLayout(self.right_pane)
        right_layout.setSpacing(20)

        # Dummy project data
        projects = ["Project A", "Project Beta", "Super Project", "Big Project", "Tiny Project", "Amazing Project"]

        # Add thumbnails for each project
        row = 0
        col = 0
        for project in projects:
            # Create a container for each project
            project_widget = self.create_project_thumbnail(project)
            right_layout.addWidget(project_widget, row, col)

            col += 1
            if col == 3:  # 3 items per row
                col = 0
                row += 1

        # Set layout for central widget
        central_layout.addWidget(self.left_pane)
        central_layout.addWidget(self.right_pane)

        self.setCentralWidget(central_widget)

        # Create user info panel (hidden by default)
        self.user_info_panel = self.create_user_info_panel()
        self.user_info_panel.setGeometry(0, 0, 150, 0)  # Initially hidden (height 0)

        # Create a slide-in animation for the user info panel
        self.animation = QPropertyAnimation(self.user_info_panel, b"geometry")
        self.animation.setDuration(300)
        self.animation.setEasingCurve(Union[QEasingCurve, QEasingCurve.Type])

        # Connect the user info button to toggle the panel visibility
        self.user_info_button.clicked.connect(self.toggle_user_info_panel)

    def create_user_info_panel(self):
        """
        Creates a user info panel that slides in from the left.
        """
        panel = QWidget(self)
        panel.setStyleSheet("background-color: #2c3e50; color: white; padding: 10px;")

        layout = QVBoxLayout(panel)
        
        name_label = QLabel("Name: John Doe", self)
        name_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        
        designation_label = QLabel("Designation: Developer", self)
        designation_label.setStyleSheet("font-size: 16px;")

        layout.addWidget(name_label)
        layout.addWidget(designation_label)

        panel.setLayout(layout)

        return panel

    # def toggle_user_info_panel(self):
    #     """
    #     Toggles the visibility of the user info panel with an animation.
    #     """
    #     if self.user_info_panel.height() == 0:
    #         # Slide in (expand)
    #         self.animation.setStartValue(self.user_info_panel.geometry())
    #         self.animation.setEndValue(QRect(0, 0, 150, 100))
    #         self.animation.start()
    #     else:
    #         # Slide out (collapse)
    #         self.animation.setStartValue(self.user_info_panel.geometry())
    #         self.animation.setEndValue(QRect(0, 0, 150, 0))
    #         self.animation.start()

    def toggle_user_info_panel(self):
        if self.user_info_panel.height() == 0 :
            self.animation.setStartValue(self.user_info_panle.geometry())
            self.animation.setEndValue(QRect(0,0,150,100))
            self.animation.setEasingCurve(QEasingCurve.InOutQuad)
            self.animation.start()

        else:
            self.animation.setStartValue(self.user_info_panle.geometry())
            self.animation.setEndValue(QRect(0,0,150,0))
            self.animation.setEasingCurve(QEasingCurve.InOutQuad)
            self.animation.start()

    
    
    
    def create_project_thumbnail(self, project_name):
        """
        Create a project thumbnail with the first character of the project name.
        """
        project_widget = QWidget(self)
        project_widget.setObjectName("project-widget")

        layout = QVBoxLayout(project_widget)

        # Generate random color for the first letter and project name on creation
        initial_random_color = self.random_color()

        # Add the big character (first letter of the project name)
        project_first_letter = QLabel(project_name[0], self)
        project_first_letter.setObjectName("project-first-letter")
        project_first_letter.setAlignment(Qt.AlignCenter)
        project_first_letter.setStyleSheet(f"background-color: {initial_random_color.name()}; font-size: 30px; font-weight: bold; color: white; padding: 10px; border-radius: 50%;")
        
        # Add the full project name
        project_full_name = QLabel(project_name, self)
        project_full_name.setObjectName("project-name")
        project_full_name.setAlignment(Qt.AlignCenter)
        project_full_name.setStyleSheet("cursor: pointer; color: #333333; font-size: 14px; font-weight: normal;")

        # Make project name clickable
        project_widget.setCursor(QCursor(Qt.PointingHandCursor))  # Set the cursor to hand on hover
        project_full_name.mousePressEvent = lambda event: self.on_project_clicked(project_name)

        # Hover effect: Change the background color when the mouse enters the project widget
        project_widget.enterEvent = lambda event: self.on_hover_enter(project_first_letter)
        project_widget.leaveEvent = lambda event: self.on_hover_leave(project_first_letter, initial_random_color)

        # Add both to the layout
        layout.addWidget(project_first_letter)
        layout.addWidget(project_full_name)

        return project_widget

    def random_color(self):
        """
        Generates a random color using QColor.
        """
        return QColor(random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))

    def on_project_clicked(self, project_name):
        """
        Callback when a project thumbnail is clicked.
        """
        print(f"Project {project_name} clicked!")

    def on_hover_enter(self, label):
        """
        Change the background color on hover.
        """
        new_random_color = self.random_color()
        label.setStyleSheet(f"background-color: {new_random_color.name()}; font-size: 30px; font-weight: bold; color: white; padding: 10px; border-radius: 50%;")

    def on_hover_leave(self, label, original_color):
        """
        Revert back to the original background color after hover.
        """
        label.setStyleSheet(f"background-color: {original_color.name()}; font-size: 30px; font-weight: bold; color: white; padding: 10px; border-radius: 50%;")

    def load_stylesheet(self):
        """
        Load external CSS stylesheet into the application.
        """
        with open("dashboard_styles.css", "r") as file:
            stylesheet = file.read()
            self.setStyleSheet(stylesheet)

    def create_3d_button(self, text, icon_path):
        """
        Creates a 3D button with funky hover effect and an icon.
        """
        button = QPushButton(text, self)
        button.setObjectName("funky-button")
        button.setIcon(QIcon(icon_path))  # Set the icon for the button
        button.setIconSize(QSize(30, 30))  # Corrected icon size usage
        return button