#-------------------------------------------------------------------
# 书包生产记账系统 (bagwage)
#
# 工具链：Qt 5.9.1 / MinGW 5.3 (32bit) / qmake
# 注意：本工程必须用 qmake(moc/uic) 构建，不能用单文件 g++ 直接编译。
#-------------------------------------------------------------------

QT += core gui widgets sql charts

CONFIG += c++11 release
CONFIG -= app_bundle debug_and_release

# MSVC：源码是 UTF-8（含中文注释和字符串），不显式声明会被按 GBK 解析，
# 报 C2001 / C4819。MinGW 不需要这个开关（默认就按 UTF-8 读）。
msvc {
    QMAKE_CFLAGS   += /utf-8
    QMAKE_CXXFLAGS += /utf-8
}

# 开发构建带控制台，方便看 --selftest 的输出；
# 打包时用 qmake "CONFIG+=package" 去掉黑框（GUI 程序不要控制台）
!contains(CONFIG, package): CONFIG += console

TEMPLATE = app
TARGET   = bagwage
VERSION  = 1.0.0.0

# Windows 资源：应用图标 + 文件属性（右键「属性 → 详细信息」可见）
RC_FILE  = bagwage.rc

# 图标同时打进 Qt 资源，供 QApplication::setWindowIcon 使用
RESOURCES += resources.qrc

# 源码按层放进子目录；INCLUDEPATH 只加工程根目录，
# include 时写全相对路径（如 "db/dbmanager.h"），避免同名头文件撞车。
INCLUDEPATH += $$PWD

SOURCES += \
    main.cpp \
    selftest.cpp \
    db/dbmanager.cpp \
    db/transaction.cpp \
    dao/bagdao.cpp \
    dao/bagprocessdao.cpp \
    dao/employeedao.cpp \
    dao/orderdao.cpp \
    dao/orderdetaildao.cpp \
    dao/processdao.cpp \
    dao/wagedao.cpp \
    service/bagservice.cpp \
    service/chartworker.cpp \
    service/employeeservice.cpp \
    service/monthcatalog.cpp \
    service/orderservice.cpp \
    service/processservice.cpp \
    service/wageservice.cpp \
    ui/mainwindow.cpp \
    ui/bagdialog.cpp \
    ui/chartpage.cpp \
    ui/employeedialog.cpp \
    ui/orderdialog.cpp \
    ui/processdialog.cpp

HEADERS += \
    selftest.h \
    dao/models.h \
    dao/bagdao.h \
    dao/bagprocessdao.h \
    db/dbmanager.h \
    db/transaction.h \
    dao/employeedao.h \
    dao/orderdao.h \
    dao/orderdetaildao.h \
    dao/processdao.h \
    dao/wagedao.h \
    service/serviceresult.h \
    service/bagservice.h \
    service/chartworker.h \
    service/employeeservice.h \
    service/monthcatalog.h \
    service/orderservice.h \
    service/processservice.h \
    service/wageservice.h \
    ui/mainwindow.h \
    ui/bagdialog.h \
    ui/chartpage.h \
    ui/employeedialog.h \
    ui/orderdialog.h \
    ui/processdialog.h
