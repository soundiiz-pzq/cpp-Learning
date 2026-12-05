// 界面快照工具（开发辅助，不参与 bagwage.pro 的正常构建）。
//
// 用途：在无显示器 / 窗口被遮挡 / 会话不允许前台激活的机器上，
// 直接把指定页渲染成 PNG，用于人工核对界面（列宽、提示文案、表格内容）。
//
// 用法：
//   set BAGWAGE_DB=C:\path\to\demo.db      :: 可选，默认用程序目录的 bagwage.db
//   ui_snapshot.exe out.png [tabIndex] [yyyy-MM]
//
// tabIndex：0 员工 / 1 工序 / 2 书包 / 3 订单 / 4 工资 / 5 图表（默认 4）。
// yyyy-MM  ：可选，只对工资/图表页生效，用来切到指定月份。
//
// 编译方式（在 bagwage 目录，工具链已进 PATH）见 README「界面快照」一节。

#include "db/dbmanager.h"
#include "ui/mainwindow.h"

#include <QApplication>
#include <QComboBox>
#include <QPixmap>
#include <QStringList>
#include <QTabWidget>

#include <cstdio>

int main(int argc, char *argv[])
{
    QApplication app(argc, argv);
    app.setApplicationName(QStringLiteral("bagwage"));

    const QStringList args = app.arguments();
    if (args.size() < 2) {
        fprintf(stderr, "usage: ui_snapshot.exe <out.png> [tabIndex]\n");
        return 2;
    }

    QString error;
    if (!DatabaseManager::open(&error) || !DatabaseManager::ensureSchema(&error)) {
        fprintf(stderr, "open db failed: %s\n", qPrintable(error));
        return 1;
    }

    int tabIndex = 4;
    if (args.size() >= 3)
        tabIndex = args.at(2).toInt();

    MainWindow window;
    window.resize(1000, 640);
    window.show();

    QTabWidget *tabs = window.findChild<QTabWidget *>();
    if (tabs && tabIndex >= 0 && tabIndex < tabs->count())
        tabs->setCurrentIndex(tabIndex);

    // 可选：切到指定月份（工资页 / 图表页各有一个月份下拉）
    if (args.size() >= 4) {
        const QString month = args.at(3);
        const char *names[2] = {"wageMonthCombo", "chartMonthCombo"};
        for (int i = 0; i < 2; ++i) {
            QComboBox *combo = window.findChild<QComboBox *>(QLatin1String(names[i]));
            if (!combo)
                continue;
            const int index = combo->findData(month);
            if (index >= 0)
                combo->setCurrentIndex(index);
        }
    }

    // 让工资页的首次汇总、表格填行都跑完（都是主线程同步逻辑）
    QCoreApplication::processEvents();

    const QPixmap shot = window.grab();
    if (!shot.save(args.at(1))) {
        fprintf(stderr, "save failed: %s\n", qPrintable(args.at(1)));
        DatabaseManager::close();
        return 1;
    }

    printf("saved %s (%dx%d)\n", qPrintable(args.at(1)), shot.width(), shot.height());
    DatabaseManager::close();
    return 0;
}
