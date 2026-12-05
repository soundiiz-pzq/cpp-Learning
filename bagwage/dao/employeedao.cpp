#include "dao/employeedao.h"
#include "db/dbmanager.h"

#include <QSqlDatabase>
#include <QSqlQuery>
#include <QSqlError>
#include <QVariant>

// 声明 QSqlDatabase 对象，用于获取数据库连接
static QSqlDatabase mainDb()
{
    // 返回主数据库连接
    return QSqlDatabase::database(QLatin1String(DatabaseManager::kMainConnection), false);
}

// 获取所有员工信息
QList<Employee> EmployeeDao::listAll()
{
    // 初始化空的结果列表
    QList<Employee> result;
    // 检查数据库是否打开
    QSqlDatabase db = mainDb();
    if (!db.isOpen()) {
        m_lastError = QStringLiteral("数据库未打开");
        return result;
    }

    // 执行 SELECT 查询，按 id 顺序获取所有员工信息
    QSqlQuery q(db);
    if (!q.exec(QStringLiteral("SELECT id, name, floor FROM employee ORDER BY id"))) {
        m_lastError = q.lastError().text();
        return result;
    }
    // 遍历查询结果，填充 Employee 对象到结果列表
    while (q.next()) {
        Employee e;
        e.id = q.value(0).toInt();
        e.name = q.value(1).toString();
        e.floor = q.value(2).toString();
        result << e;
    }
    return result;
}

// 根据员工 id 获取员工信息
bool EmployeeDao::findById(int id, Employee *out)
{
    // 检查数据库是否打开
    QSqlDatabase db = mainDb();
    if (!db.isOpen()) {
        m_lastError = QStringLiteral("数据库未打开");
        return false;
    }

    // 执行带参数的 SELECT 查询，查找指定 id 的员工
    QSqlQuery q(db);
    q.prepare(QStringLiteral("SELECT id, name, floor FROM employee WHERE id = ?"));
    q.addBindValue(id);
    if (!q.exec()) {
        m_lastError = q.lastError().text();
        return false;
    }
    // 如果没有找到员工，设置错误信息
    if (!q.next()) {
        m_lastError = QStringLiteral("员工不存在（id=%1）").arg(id);
        return false;
    }
    // 填充员工信息到 out 对象
    if (out) {
        out->id = q.value(0).toInt();
        out->name = q.value(1).toString();
        out->floor = q.value(2).toString();
    }
    return true;
}

// 插入新员工信息
bool EmployeeDao::insert(Employee *out)
{
    // 检查数据库是否打开
    QSqlDatabase db = mainDb();
    if (!db.isOpen()) {
        m_lastError = QStringLiteral("数据库未打开");
        return false;
    }

    // 准备 INSERT 查询，插入新员工，不指定 id 由数据库自动生成
    QSqlQuery q(db);
    q.prepare(QStringLiteral("INSERT INTO employee(name, floor) VALUES (?, ?)"));
    q.addBindValue(out->name);
    q.addBindValue(out->floor);
    if (!q.exec()) {
        m_lastError = q.lastError().text();
        return false;
    }
    // 获取自动生成的 id 并赋值给 out 对象
    out->id = q.lastInsertId().toInt();
    return true;
}

// 更新员工信息
bool EmployeeDao::update(const Employee &e)
{
    // 检查数据库是否打开
    QSqlDatabase db = mainDb();
    if (!db.isOpen()) {
        m_lastError = QStringLiteral("数据库未打开");
        return false;
    }

    // 准备 UPDATE 查询，更新指定 id 的员工信息
    QSqlQuery q(db);
    q.prepare(QStringLiteral("UPDATE employee SET name = ?, floor = ? WHERE id = ?"));
    q.addBindValue(e.name);
    q.addBindValue(e.floor);
    q.addBindValue(e.id);
    if (!q.exec()) {
        m_lastError = q.lastError().text();
        return false;
    }
    // 检查是否有更新的行，如果没有则设置错误信息
    if (q.numRowsAffected() == 0) {
        m_lastError = QStringLiteral("没有找到要更新的员工（id=%1）").arg(e.id);
        return false;
    }
    return true;
}

// 删除指定 id 的员工
bool EmployeeDao::remove(int id)
{
    // 检查数据库是否打开
    QSqlDatabase db = mainDb();
    if (!db.isOpen()) {
        m_lastError = QStringLiteral("数据库未打开");
        return false;
    }

    // 准备 DELETE 查询，删除指定 id 的员工
    QSqlQuery q(db);
    q.prepare(QStringLiteral("DELETE FROM employee WHERE id = ?"));
    q.addBindValue(id);
    if (!q.exec()) {
        m_lastError = q.lastError().text();
        return false;
    }
    return true;
}

// 统计指定员工的订单数量
int EmployeeDao::countOrderDetails(int empId)
{
    // 检查数据库是否打开
    QSqlDatabase db = mainDb();
    if (!db.isOpen()) {
        m_lastError = QStringLiteral("数据库未打开");
        return -1;
    }

    // 执行 SELECT 查询，统计指定员工的订单数量
    QSqlQuery q(db);
    q.prepare(QStringLiteral("SELECT COUNT(*) FROM order_detail WHERE emp_id = ?"));
    q.addBindValue(empId);
    if (!q.exec() || !q.next()) {
        m_lastError = q.lastError().text();
        return -1;
    }
    // 返回统计的数量
    return q.value(0).toInt();
}