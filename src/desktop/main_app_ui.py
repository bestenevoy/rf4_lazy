# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'main_app.ui'
##
## Created by: Qt User Interface Compiler version 6.7.2
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QAction, QBrush, QColor, QConicalGradient,
    QCursor, QFont, QFontDatabase, QGradient,
    QIcon, QImage, QKeySequence, QLinearGradient,
    QPainter, QPalette, QPixmap, QRadialGradient,
    QTransform)
from PySide6.QtWidgets import (QApplication, QCheckBox, QGroupBox, QLabel,
    QLineEdit, QMainWindow, QMenu, QMenuBar,
    QPushButton, QRadioButton, QSizePolicy, QStatusBar,
    QTabWidget, QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(276, 480)
        self.actionaccount = QAction(MainWindow)
        self.actionaccount.setObjectName(u"actionaccount")
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.main = QTabWidget(self.centralwidget)
        self.main.setObjectName(u"main")
        self.main.setGeometry(QRect(0, 0, 630, 310))
        self.main.setAutoFillBackground(False)
        self.base = QWidget()
        self.base.setObjectName(u"base")
        self.select_mode = QGroupBox(self.base)
        self.select_mode.setObjectName(u"select_mode")
        self.select_mode.setEnabled(True)
        self.select_mode.setGeometry(QRect(0, 0, 118, 100))
        self.bottom_rod = QRadioButton(self.select_mode)
        self.bottom_rod.setObjectName(u"bottom_rod")
        self.bottom_rod.setGeometry(QRect(10, 60, 98, 20))
        self.bottom_rod.setChecked(False)
        self.float_rod = QRadioButton(self.select_mode)
        self.float_rod.setObjectName(u"float_rod")
        self.float_rod.setGeometry(QRect(10, 20, 98, 20))
        self.spin_rod = QRadioButton(self.select_mode)
        self.spin_rod.setObjectName(u"spin_rod")
        self.spin_rod.setGeometry(QRect(10, 40, 98, 20))
        self.spin_rod.setChecked(True)
        self.button_locate_window = QPushButton(self.base)
        self.button_locate_window.setObjectName(u"button_locate_window")
        self.button_locate_window.setGeometry(QRect(180, 250, 91, 24))
        self.unmarked_release_enabled = QCheckBox(self.base)
        self.unmarked_release_enabled.setObjectName(u"unmarked_release_enabled")
        self.unmarked_release_enabled.setGeometry(QRect(180, 0, 91, 20))
        self.unmarked_release_enabled.setMinimumSize(QSize(91, 20))
        self.unmarked_release_enabled.setMaximumSize(QSize(91, 20))
        self.button_show_window = QPushButton(self.base)
        self.button_show_window.setObjectName(u"button_show_window")
        self.button_show_window.setGeometry(QRect(180, 220, 91, 24))
        self.main.addTab(self.base, "")
        self.bottom_tab = QWidget()
        self.bottom_tab.setObjectName(u"bottom_tab")
        self.bottom_power_label = QLabel(self.bottom_tab)
        self.bottom_power_label.setObjectName(u"bottom_power_label")
        self.bottom_power_label.setGeometry(QRect(10, 10, 53, 15))
        self.bottom_power = QLineEdit(self.bottom_tab)
        self.bottom_power.setObjectName(u"bottom_power")
        self.bottom_power.setGeometry(QRect(50, 10, 113, 21))
        self.bottom_power.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        self.bottom_power.setMaxLength(3)
        self.bottom_rod_interval = QLineEdit(self.bottom_tab)
        self.bottom_rod_interval.setObjectName(u"bottom_rod_interval")
        self.bottom_rod_interval.setGeometry(QRect(50, 40, 113, 21))
        self.bottom_rod_interval.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        self.bottom_rod_interval.setMaxLength(3)
        self.bottom_power_label_2 = QLabel(self.bottom_tab)
        self.bottom_power_label_2.setObjectName(u"bottom_power_label_2")
        self.bottom_power_label_2.setGeometry(QRect(10, 40, 53, 15))
        self.enable_bottom_poll = QCheckBox(self.bottom_tab)
        self.enable_bottom_poll.setObjectName(u"enable_bottom_poll")
        self.enable_bottom_poll.setEnabled(True)
        self.enable_bottom_poll.setGeometry(QRect(170, 40, 80, 19))
        self.main.addTab(self.bottom_tab, "")
        self.bottom_power_label.raise_()
        self.bottom_power.raise_()
        self.bottom_power_label_2.raise_()
        self.enable_bottom_poll.raise_()
        self.bottom_rod_interval.raise_()
        self.float_tab = QWidget()
        self.float_tab.setObjectName(u"float_tab")
        self.float_power_label = QLabel(self.float_tab)
        self.float_power_label.setObjectName(u"float_power_label")
        self.float_power_label.setGeometry(QRect(10, 10, 53, 15))
        self.float_power = QLineEdit(self.float_tab)
        self.float_power.setObjectName(u"float_power")
        self.float_power.setGeometry(QRect(50, 10, 113, 21))
        self.float_power.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        self.float_power.setMaxLength(3)
        self.main.addTab(self.float_tab, "")
        self.power = QPushButton(self.centralwidget)
        self.power.setObjectName(u"power")
        self.power.setGeometry(QRect(10, 380, 121, 41))
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.power.sizePolicy().hasHeightForWidth())
        self.power.setSizePolicy(sizePolicy)
        self.power.setMinimumSize(QSize(121, 41))
        self.power.setMaximumSize(QSize(121, 41))
        self.power.setFlat(False)
        self.screenshot = QPushButton(self.centralwidget)
        self.screenshot.setObjectName(u"screenshot")
        self.screenshot.setGeometry(QRect(140, 380, 121, 41))
        sizePolicy.setHeightForWidth(self.screenshot.sizePolicy().hasHeightForWidth())
        self.screenshot.setSizePolicy(sizePolicy)
        self.screenshot.setMinimumSize(QSize(121, 41))
        self.screenshot.setMaximumSize(QSize(121, 41))
        self.screenshot.setFlat(False)
        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 276, 21))
        self.menuRf4 = QMenu(self.menubar)
        self.menuRf4.setObjectName(u"menuRf4")
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.menubar.addAction(self.menuRf4.menuAction())
        self.menuRf4.addAction(self.actionaccount)

        self.retranslateUi(MainWindow)

        self.main.setCurrentIndex(0)


        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"Rf4 Lazy", None))
        self.actionaccount.setText(QCoreApplication.translate("MainWindow", u"account", None))
        self.select_mode.setTitle(QCoreApplication.translate("MainWindow", u"\u9009\u62e9\u6a21\u5f0f", None))
        self.bottom_rod.setText(QCoreApplication.translate("MainWindow", u"\u6c34\u5e95\u6746", None))
        self.float_rod.setText(QCoreApplication.translate("MainWindow", u"\u6d6e\u5b50\u6746", None))
        self.spin_rod.setText(QCoreApplication.translate("MainWindow", u"\u7eba\u8f66\u6746", None))
        self.button_locate_window.setText(QCoreApplication.translate("MainWindow", u"\u6821\u51c6\u7a97\u53e3\u4f4d\u7f6e", None))
        self.unmarked_release_enabled.setText(QCoreApplication.translate("MainWindow", u"\u4e0d\u8fbe\u6807\u91ca\u653e", None))
        self.button_show_window.setText(QCoreApplication.translate("MainWindow", u"\u663e\u793a\u7a97\u53e3", None))
        self.main.setTabText(self.main.indexOf(self.base), QCoreApplication.translate("MainWindow", u"\u57fa\u7840", None))
        self.bottom_power_label.setText(QCoreApplication.translate("MainWindow", u"\u529b\u5ea6", None))
        self.bottom_rod_interval.setText("")
        self.bottom_power_label_2.setText(QCoreApplication.translate("MainWindow", u"\u8f6e\u8be2", None))
        self.enable_bottom_poll.setText(QCoreApplication.translate("MainWindow", u"\u542f\u7528\u8f6e\u8be2", None))
        self.main.setTabText(self.main.indexOf(self.bottom_tab), QCoreApplication.translate("MainWindow", u"\u6c34\u5e95\u6746", None))
        self.float_power_label.setText(QCoreApplication.translate("MainWindow", u"\u529b\u5ea6", None))
        self.main.setTabText(self.main.indexOf(self.float_tab), QCoreApplication.translate("MainWindow", u"\u624b\u7aff", None))
        self.power.setText(QCoreApplication.translate("MainWindow", u"\u542f\u52a8 F3", None))
        self.screenshot.setText(QCoreApplication.translate("MainWindow", u"\u622a\u56fe", None))
        self.menuRf4.setTitle(QCoreApplication.translate("MainWindow", u"Rf4", None))
    # retranslateUi

