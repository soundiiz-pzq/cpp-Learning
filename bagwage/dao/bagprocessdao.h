#ifndef BAGPROCESSDAO_H
#define BAGPROCESSDAO_H

#include "dao/models.h" // 包含定义BagProcess和相关数据结构的文件

#include <QList>        // 包含Qt的列表容器类

// bag_process 表：书包 × 工序 的计件单价。
// 这张表没有独立界面，永远跟着「编辑书包」走，所以只需要按书包整体读写。
class BagProcessDao
{
public:
    QList<BagProcess> listByBag(int bagId); // 根据书包ID获取所有工序单价列表
    int               countByBag(int bagId); // 根据书包ID统计工序单价数量

    // 整组替换：先删该书包所有单价行，再逐条插入。
    // 调用方负责包事务（见 BagService::save）。
    bool removeByBag(int bagId); // 根据书包ID删除所有工序单价
    bool insert(const BagProcess &bp); // 插入新的工序单价记录

    // 查某书包某工序的单价；没有配置时返回 false（金额不能按 0 算）
    bool findPrice(int bagId, int processId, double *price); // 根据书包ID和工序ID查找单价

    QString lastError() const { return m_lastError; } // 获取最后一个错误信息

private:
    QString m_lastError; // 用于存储错误信息的私有成员变量
};

#endif // BAGPROCESSDAO_H
