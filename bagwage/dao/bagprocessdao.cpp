
#include "dao/bagprocessdao.h" // 包含BagProcessDao类的声明文件
#include "db/dbmanager.h"    // 包含数据库管理类的声明文件

#include <QSqlDatabase>      // 包含Qt数据库模块
#include <QSqlError>        // 包含Qt数据库错误处理模块
#include <QSqlQuery>        // 包含Qt数据库查询模块
#include <QVariant>         // 包含Qt变体类型

static QSqlDatabase mainDb() // 声明一个获取主数据库连接的静态函数
{
    return QSqlDatabase::database(QLatin1String(DatabaseManager::kMainConnection), false); // 返回主数据库连接
}

QList<BagProcess> BagProcessDao::listByBag(int bagId) // 声明listByBag成员函数，根据bagId查询记录
{
    QList<BagProcess> result; // 初始化结果列表
    QSqlDatabase db = mainDb(); // 获取数据库连接
    if (!db.isOpen()) {         // 检查数据库是否打开
        m_lastError = QStringLiteral("数据库未打开"); // 记录错误信息
        return result;          // 返回空结果
    }

    QSqlQuery q(db);           // 创建查询对象
    q.prepare(QStringLiteral( // 准备SQL查询语句
        "SELECT id, bag_id, process_id, price FROM bag_process "
        "WHERE bag_id = ? ORDER BY process_id")); 
    q.addBindValue(bagId);     // 绑定参数：bagId        
     if (!q.exec()) { // 检查查询是否执行成功
            m_lastError = q.lastError().text(); // 获取并记录错误信息
            return result; // 返回空结果
        }
        while (q.next()) { // 遍历查询结果
            BagProcess bp; // 创建一个BagProcess对象
            bp.id = q.value(0).toInt(); // 读取id字段值
            bp.bagId = q.value(1).toInt(); // 读取bag_id字段值
            bp.processId = q.value(2).toInt(); // 读取process_id字段值
            bp.price = q.value(3).toDouble(); // 读取price字段值
            result << bp; // 将对象添加到结果列表中
        }
        return result; // 返回查询结果
    }
    
    int BagProcessDao::countByBag(int bagId) // 声明countByBag成员函数，根据bagId统计记录数
    {
        QSqlDatabase db = mainDb(); // 获取数据库连接
        if (!db.isOpen()) {         // 检查数据库是否打开
            m_lastError = QStringLiteral("数据库未打开"); // 记录错误信息
            return -1;              // 返回-1表示失败
        }
    
        QSqlQuery q(db);           // 创建查询对象
        q.prepare(QStringLiteral("SELECT COUNT(*) FROM bag_process WHERE bag_id = ?")); // 准备统计查询语句
        q.addBindValue(bagId);     // 绑定参数：bagId
        if (!q.exec() || !q.next()) { // 执行查询并检查结果
            m_lastError = q.lastError().text(); // 获取并记录错误信息
            return -1;                   // 返回-1表示失败
        }
        return q.value(0).toInt();    // 返回统计结果
    }
    
    bool BagProcessDao::removeByBag(int bagId) // 声明removeByBag成员函数，根据bagId删除记录
    {
        QSqlDatabase db = mainDb(); // 获取数据库连接
        if (!db.isOpen()) {         // 检查数据库是否打开
            m_lastError = QStringLiteral("数据库未打开"); // 记录错误信息
            return false;           // 返回false表示失败
        }
    
        QSqlQuery q(db);           // 创建查询对象
        q.prepare(QStringLiteral("DELETE FROM bag_process WHERE bag_id = ?")); // 准备删除语句
        q.addBindValue(bagId);     // 绑定参数：bagId
        if (!q.exec()) {           // 执行删除操作
            m_lastError = q.lastError().text(); // 获取并记录错误信息
            return false;          // 返回false表示失败
        }
        return true;               // 返回true表示删除成功
    }
    
    bool BagProcessDao::insert(const BagProcess &bp) // 声明insert成员函数，插入新记录
    {
        QSqlDatabase db = mainDb(); // 获取数据库连接
        if (!db.isOpen()) {         // 检查数据库是否打开
            m_lastError = QStringLiteral("数据库未打开"); // 记录错误信息
            return false;           // 返回false表示失败
        }
    
        QSqlQuery q(db);           // 创建查询对象
        q.prepare(QStringLiteral( // 准备插入语句
            "INSERT INTO bag_process(bag_id, process_id, price) VALUES (?, ?, ?)"));
        q.addBindValue(bp.bagId);  // 绑定参数：bagId
        q.addBindValue(bp.processId); // 绑定参数：processId
        q.addBindValue(bp.price);  // 绑定参数：price
        if (!q.exec()) {           // 执行插入操作
            m_lastError = q.lastError().text(); // 获取并记录错误信息
            return false;          // 返回false表示失败
        }
        return true;               // 返回true表示插入成功
    }
    
    bool BagProcessDao::findPrice(int bagId, int processId, double *price) // 声明findPrice成员函数，查找价格
    {
        QSqlDatabase db = mainDb(); // 获取数据库连接
        if (!db.isOpen()) {         // 检查数据库是否打开
            m_lastError = QStringLiteral("数据库未打开"); // 记录错误信息
            return false;           // 返回false表示失败
        }
    
        QSqlQuery q(db);           // 创建查询对象
        q.prepare(QStringLiteral(
            "SELECT price FROM bag_process WHERE bag_id = ? AND process_id = ?")); // 准备查询价格语句
        q.addBindValue(bagId);     // 绑定参数：bagId
        q.addBindValue(processId); // 绑定参数：processId
        if (!q.exec()) {           // 执行查询操作
            m_lastError = q.lastError().text(); // 获取并记录错误信息
            return false;          // 返回false表示失败
        }
        if (!q.next())             // 检查是否有结果
            return false;          // 没有找到记录，返回false
    
        if (price)                 // 如果price指针有效
            *price = q.value(0).toDouble(); // 将价格赋值给price
        return true;               // 返回true表示查找成功
    }
