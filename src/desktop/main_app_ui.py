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
from PySide6.QtWidgets import (QApplication, QCheckBox, QFrame, QGroupBox,
    QMainWindow, QMenu, QMenuBar, QPushButton,
    QRadioButton, QSizePolicy, QStatusBar, QTabWidget,
    QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(268, 480)
        self.actionaccount = QAction(MainWindow)
        self.actionaccount.setObjectName(u"actionaccount")
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.line = QFrame(self.centralwidget)
        self.line.setObjectName(u"line")
        self.line.setGeometry(QRect(0, 310, 621, 20))
        self.line.setFrameShape(QFrame.Shape.HLine)
        self.line.setFrameShadow(QFrame.Shadow.Sunken)
        self.tabWidget = QTabWidget(self.centralwidget)
        self.tabWidget.setObjectName(u"tabWidget")
        self.tabWidget.setGeometry(QRect(0, 0, 630, 310))
        self.tabWidget.setAutoFillBackground(False)
        self.base = QWidget()
        self.base.setObjectName(u"base")
        self.select_mode = QGroupBox(self.base)
        self.select_mode.setObjectName(u"select_mode")
        self.select_mode.setEnabled(True)
        self.select_mode.setGeometry(QRect(0, 0, 231, 271))
        self.select_mode.setAlignment(Qt.AlignmentFlag.AlignLeading|Qt.AlignmentFlag.AlignLeft|Qt.AlignmentFlag.AlignTop)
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
        self.unmarked_release_enabled = QCheckBox(self.select_mode)
        self.unmarked_release_enabled.setObjectName(u"unmarked_release_enabled")
        self.unmarked_release_enabled.setGeometry(QRect(130, 20, 91, 20))
        self.unmarked_release_enabled.setMinimumSize(QSize(91, 20))
        self.unmarked_release_enabled.setMaximumSize(QSize(91, 20))
        self.locate_window = QPushButton(self.select_mode)
        self.locate_window.setObjectName(u"locate_window")
        self.locate_window.setGeometry(QRect(124, 240, 91, 24))
        self.bottom_rod.raise_()
        self.float_rod.raise_()
        self.spin_rod.raise_()
        self.locate_window.raise_()
        self.unmarked_release_enabled.raise_()
        self.tabWidget.addTab(self.base, "")
        self.rod_2 = QWidget()
        self.rod_2.setObjectName(u"rod_2")
        self.tabWidget.addTab(self.rod_2, "")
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
        self.menubar.setGeometry(QRect(0, 0, 268, 33))
        self.menuRf4 = QMenu(self.menubar)
        self.menuRf4.setObjectName(u"menuRf4")
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.menubar.addAction(self.menuRf4.menuAction())
        self.menuRf4.addAction(self.actionaccount)

        self.retranslateUi(MainWindow)

        self.tabWidget.setCurrentIndex(0)


        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"Rf4 Lazy", None))
        self.actionaccount.setText(QCoreApplication.translate("MainWindow", u"account", None))
        self.select_mode.setTitle(QCoreApplication.translate("MainWindow", u"\u9009\u62e9\u6a21\u5f0f", None))
        self.bottom_rod.setText(QCoreApplication.translate("MainWindow", u"\u6c34\u5e95\u6746", None))
        self.float_rod.setText(QCoreApplication.translate("MainWindow", u"\u6d6e\u5b50\u6746", None))
        self.spin_rod.setText(QCoreApplication.translate("MainWindow", u"\u7eba\u8f66\u6746", None))
        self.unmarked_release_enabled.setText(QCoreApplication.translate("MainWindow", u"\u4e0d\u8fbe\u6807\u91ca\u653e", None))
        self.locate_window.setText(QCoreApplication.translate("MainWindow", u"\u6821\u51c6\u7a97\u53e3\u4f4d\u7f6e", None))
        self.tabWidget.setTabText(self.tabWidget.indexOf(self.base), QCoreApplication.translate("MainWindow", u"\u57fa\u7840", None))
        self.tabWidget.setTabText(self.tabWidget.indexOf(self.rod_2), QCoreApplication.translate("MainWindow", u"Tab 2", None))
        self.power.setText(QCoreApplication.translate("MainWindow", u"\u542f\u52a8 F3", None))
        self.screenshot.setText(QCoreApplication.translate("MainWindow", u"\u622a\u56fe", None))
        self.menuRf4.setTitle(QCoreApplication.translate("MainWindow", u"Rf4", None))
    # retranslateUi

