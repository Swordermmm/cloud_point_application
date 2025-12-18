# -*- coding: utf-8 -*-
import sys
import pyvistaqt as pvqt
from PyQt5.QtWidgets import QFileDialog
from PyQt5.QtWidgets import QApplication, QMainWindow, QAction, QMessageBox, QVBoxLayout, QWidget, QLabel

from interactions import import_pcd, edit_pcd, save_pcd
from filtering import preprocess_file

class SecondaryWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Управление")
        self.resize(500, 300)
        self.centralWidget = QLabel("""    Управление:
            K - фиксация экрана и перевод из свободного режима в режим выбора
            После этого можно с помощью ЛКМ выбрать прямоугольную область
            Или CTRL + ЛКМ для произвольной области
            C - Получение области точки с последующим уничтожением невыбранной области
            S - Сохранение выбранной области точек
            F - Переход в свободный режим""")
        self.setCentralWidget(self.centralWidget)
        

class MainWindow(QMainWindow):
    """Основное окно"""
    def __init__(self, parent=None):
        """Инициализатор"""
        super().__init__(parent)
        
        self.filePath = ""
        
        self.setWindowTitle("Анализ облака точек")
        self.resize(1000, 600)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        self._createActions()
        self._createMenuBar()
        
        layout = QVBoxLayout()
        central_widget.setLayout(layout) 

        # Создание интератора для интеграции PyVista в Qt
        self.plotter = pvqt.BackgroundPlotter(show=False)
        layout.addWidget(self.plotter.interactor)
        
    
    def _createActions(self):
        # Создание действий для меню
        self.openAction = QAction("&Открыть...", self)
        self.openAction.setShortcut("Ctrl+O")
        self.openAction.setStatusTip("Открыть уже существующий файл")
        self.openAction.triggered.connect(self._openFile)
        
        self.saveAction = QAction("&Сохранить...", self)
        self.saveAction.setShortcut("Ctrl+S")
        self.saveAction.setStatusTip("Сохранить файл")
        self.saveAction.triggered.connect(self._saveFile)
        
        self.exitAction = QAction("&Закрыть...", self)
        self.exitAction.setShortcut("Ctrl+Q")
        self.exitAction.setStatusTip("Выйти из программы")
        self.exitAction.triggered.connect(self.close)
        
        self.cropAction = QAction("&Вручную изменить...", self)
        self.cropAction.setShortcut("Ctrl+P")
        self.cropAction.setStatusTip("Вручную вырезать часть облака точек")
        self.cropAction.triggered.connect(self._editFile)
        
        self.preprocessAction = QAction("&Обработать файл...")
        self.preprocessAction.setStatusTip("Обработать облако точек перед использованием")
        self.preprocessAction.triggered.connect(self._preprocessFile)
        
        self.aboutAction = QAction("&About", self)
        
    def _createMenuBar(self):
        menuBar = self.menuBar()

        # Меню файлов
        fileMenu = menuBar.addMenu("&Файл")
        fileMenu.addAction(self.openAction)
        fileMenu.addAction(self.saveAction)
        fileMenu.addSeparator()
        fileMenu.addAction(self.exitAction)

        # Меню для изменений
        editMenu = menuBar.addMenu("&Изменить")
        editMenu.addAction(self.cropAction)
        editMenu.addAction(self.preprocessAction)
        
        copyAction = QAction("&Копировать", self)
        copyAction.setShortcut("Ctrl+C")
        editMenu.addAction(copyAction)

        # Меню помощи
        helpMenu = menuBar.addMenu("&Помощь")
        aboutAction = QAction("&О программе", self)
        aboutAction.triggered.connect(self._showAboutDialog)
        helpMenu.addAction(aboutAction)

    def _openFile(self):
        path, _ = QFileDialog.getOpenFileName(self, "Открыть файл", "", "Cloud Points (*.ply)")
        if self.filePath != "":
            self.plotter.clear()
        self.filePath = path
        self.plotter.add_mesh(import_pcd(self.filePath))
        self.plotter.enable_eye_dome_lighting()
        self.plotter.view_isometric()
        
    def _editFile(self):
        if self.filePath != "":
            self.plotter.clear()
        secondWin = SecondaryWindow()
        secondWin.show()
        edit_pcd(self.filePath)
    
    def _saveFile(self):
        path, _ = QFileDialog.getSaveFileName(self, "Сохранить файл", "", "Cloud Points (*.ply)")
        save_pcd(path, self.filePath)

    def _showAboutDialog(self):
        QMessageBox.about(self, "About", "Пример.")
        
    def _preprocessFile(self):
        path, _ = QFileDialog.getOpenFileName(self, "Выбрать файл", "", "Cloud Points (*.pcd, *.ply, *.las, *.laz)")
        save_path, _ = QFileDialog.getSaveFileName(self, "Сохранить файл", "", "Cloud Points (*.ply)")
        preprocess_file(path, save_path)

if __name__ == "__main__":
    def run_app():
        app = QApplication(sys.argv)
        win = MainWindow()
        win.show()
        app.exec_()
    run_app()