#include "service/wageservice.h"
#include "service/monthcatalog.h"
#include "dao/wagedao.h"

#include <QHash>
#include <QtGlobal>

#include <algorithm>

namespace {

bool byCentsDesc(const WageSummary &a, const WageSummary &b)
{
    if (a.totalCents != b.totalCents)
        return a.totalCents > b.totalCents;
    return a.empId < b.empId;
}

} // namespace

QStringList WageService::months() const
{
    return MonthCatalog::withRecords();
}

QStringList WageService::selectableMonths(int recentMonths) const
{
    return MonthCatalog::selectable(recentMonths);
}

qint64 WageService::centsOf(int qty, double unitPrice)
{
    // 单价先四舍五入到分，再乘数量：0.45 -> 45 分
    return qint64(qty) * qint64(qRound64(unitPrice * 100.0));
}

QString WageService::formatCents(qint64 cents)
{
    const bool negative = cents < 0;
    const qint64 abs = negative ? -cents : cents;
    const qint64 yuan = abs / 100;
    const qint64 fen = abs % 100;
    return QStringLiteral("%1%2.%3")
        .arg(negative ? QStringLiteral("-") : QString(),
             QString::number(yuan),
             QString::number(fen).rightJustified(2, QChar('0')));
}

QList<WageSummary> WageService::monthlySummary(const QString &month,
                                               QList<WageDetailLine> *unpriced) const
{
    QList<WageSummary> result;
    if (unpriced)
        unpriced->clear();

    WageDao dao;
    const QList<WageDetailLine> lines = dao.monthLines(month);

    QHash<int, int> indexOfEmp;   // empId -> result 下标
    for (int i = 0; i < lines.size(); ++i) {
        const WageDetailLine &line = lines.at(i);

        if (!line.priced) {
            if (unpriced)
                *unpriced << line;
            continue;   // 未定价：不进总额
        }

        const qint64 cents = centsOf(line.qty, line.unitPrice);

        if (!indexOfEmp.contains(line.empId)) {
            WageSummary s;
            s.empId = line.empId;
            s.empName = line.empName;
            indexOfEmp.insert(line.empId, result.size());
            result << s;
        }

        WageSummary &s = result[indexOfEmp.value(line.empId)];
        s.lineCount += 1;
        s.totalQty += line.qty;
        s.totalCents += cents;
    }

    std::sort(result.begin(), result.end(), byCentsDesc);
    return result;
}

QList<WageBreakdown> WageService::breakdown(int empId, const QString &month) const
{
    QList<WageBreakdown> result;
    if (empId <= 0)
        return result;

    WageDao dao;
    const QList<WageDetailLine> lines = dao.monthLines(month);

    // 聚合键 = 工序 + 书包 + 单价（按分取整）。
    //
    // 必须带上单价这一段：明细存的是「保存那一刻的单价快照」，同一员工
    // 做同一道工序、甚至同一款书包，也可能因为调过价而出现两个不同的价。
    // 只按工序（旧实现）或只按「书包+工序」聚合，都会把不同单价的数量并到
    // 一行，于是「小计 ÷ 数量」对不上「单价」列。按这三段聚合后，
    // 每一行都严格满足「小计 = 数量 × 单价」。
    QHash<QString, int> indexOfRow;
    for (int i = 0; i < lines.size(); ++i) {
        const WageDetailLine &line = lines.at(i);
        if (line.empId != empId || !line.priced)
            continue;

        const qint64 priceCents = qRound64(line.unitPrice * 100.0);
        const QString key = QStringLiteral("%1:%2:%3")
                                .arg(line.processId)
                                .arg(line.bagId)
                                .arg(priceCents);
        if (!indexOfRow.contains(key)) {
            WageBreakdown b;
            b.processId = line.processId;
            b.processName = line.processName;
            b.bagId = line.bagId;
            b.bagName = line.bagName;
            b.unitPrice = double(priceCents) / 100.0;   // 与 amountCents 同一口径
            indexOfRow.insert(key, result.size());
            result << b;
        }

        WageBreakdown &b = result[indexOfRow.value(key)];
        b.totalQty += line.qty;
        b.amountCents += centsOf(line.qty, line.unitPrice);
    }

    // 工序顺序稳定；同一工序下先按书包名、再按单价排
    std::sort(result.begin(), result.end(),
              [](const WageBreakdown &a, const WageBreakdown &b) {
                  if (a.processId != b.processId)
                      return a.processId < b.processId;
                  if (a.bagName != b.bagName)
                      return a.bagName < b.bagName;
                  return a.unitPrice < b.unitPrice;
              });
    return result;
}
