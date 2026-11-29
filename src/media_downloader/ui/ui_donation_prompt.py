# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'donation_promptIRXLGU.ui'
##
## Created by: Qt User Interface Compiler version 6.12.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QDialog, QHBoxLayout, QLabel,
    QLayout, QPushButton, QSizePolicy, QSpacerItem,
    QVBoxLayout, QWidget)

class Ui_DonationPrompt(object):
    def setupUi(self, DonationPrompt):
        if not DonationPrompt.objectName():
            DonationPrompt.setObjectName(u"DonationPrompt")
        self.verticalLayout = QVBoxLayout(DonationPrompt)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayout.setSizeConstraint(QLayout.SizeConstraint.SetFixedSize)
        self.verticalLayout.setContentsMargins(20, 30, 20, 20)
        self.label = QLabel(DonationPrompt)
        self.label.setObjectName(u"label")
        font = QFont()
        font.setPointSize(14)
        font.setBold(True)
        self.label.setFont(font)

        self.verticalLayout.addWidget(self.label)

        self.horizontalSpacer_2 = QSpacerItem(400, 10, QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Minimum)

        self.verticalLayout.addItem(self.horizontalSpacer_2)

        self.label_2 = QLabel(DonationPrompt)
        self.label_2.setObjectName(u"label_2")
        self.label_2.setWordWrap(True)
        self.label_2.setOpenExternalLinks(True)

        self.verticalLayout.addWidget(self.label_2)

        self.verticalSpacer = QSpacerItem(0, 10, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.verticalLayout.addItem(self.verticalSpacer)

        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout.addItem(self.horizontalSpacer)

        self.donatePushButton = QPushButton(DonationPrompt)
        self.donatePushButton.setObjectName(u"donatePushButton")

        self.horizontalLayout.addWidget(self.donatePushButton)

        self.dismissPushButton = QPushButton(DonationPrompt)
        self.dismissPushButton.setObjectName(u"dismissPushButton")

        self.horizontalLayout.addWidget(self.dismissPushButton)


        self.verticalLayout.addLayout(self.horizontalLayout)


        self.retranslateUi(DonationPrompt)

        self.donatePushButton.setDefault(True)


        QMetaObject.connectSlotsByName(DonationPrompt)
    # setupUi

    def retranslateUi(self, DonationPrompt):
        DonationPrompt.setWindowTitle(QCoreApplication.translate("DonationPrompt", u"Consider donating", None))
        self.label.setText(QCoreApplication.translate("DonationPrompt", u"Consider donating", None))
        self.label_2.setText(QCoreApplication.translate("DonationPrompt", u"This app is the result of countless hours of development by <a href=\"https://markopejic.com\">Marko Peji\u0107</a>. If you find this app useful, please consider <a href=\"https://downloader.markopejic.com/donate\">donating</a>.", None))
        self.donatePushButton.setText(QCoreApplication.translate("DonationPrompt", u"Donate", None))
        self.dismissPushButton.setText(QCoreApplication.translate("DonationPrompt", u"No Thanks", None))
    # retranslateUi

