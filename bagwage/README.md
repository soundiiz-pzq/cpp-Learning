# bagwage — 书包生产记账系统

Qt 5.9.1 / MinGW 5.3（32 位）/ qmake / SQLite。

> **当前进度：七个阶段全部完成，已产出可独立运行的程序。**
> 功能：员工、工序、书包+单价表、订单+批量明细、订单分页与员工筛选、月度工资核算（含单价快照）、月度统计图表。
> 发布包：`dist\`（28 个文件，约 32.7 MB）；压缩包：`bagwage-1.0-win32.zip`（约 13.6 MB）。
> 打包：`package.bat` 一键生成可独立运行的程序目录。

---

## 一、目录结构

```
bagwage/
├── bagwage.pro            qmake 工程（QT += sql charts, CONFIG += c++11）
├── bagwage.rc             Windows 资源：exe 图标 + 版本信息
├── resources.qrc          Qt 资源：同一份 .ico，供窗口/任务栏图标使用
├── main.cpp               入口：加载中文翻译 → 安装窗口图标 → --selftest 或开库建表 → 主窗口
├── selftest.cpp/.h        无界面自检（跑在临时库上，不碰正式库）
├── build.bat              一键编译 / 运行 / 自检 / 清理
├── package.bat            一键打包到 .\dist（含 Qt DLL、插件、翻译）
├── dist-readme.txt        打包目录里的 README.txt 模板（给最终用户看）
├── resources/app.ico      多尺寸应用图标（16~256）
├── tools/                 开发辅助脚本
│   ├── make_icon.py       从代码生成 app.ico / app.png
│   ├── capture_window.py  截取运行中的窗口（验证界面用，需 Pillow）
│   ├── ui_snapshot.cpp    把指定页渲染成 PNG（不依赖窗口在不在前台）
│   └── build_ui_snapshot.bat  编译上面的快照工具（复用 build.bat 的 .o）
├── dao/                   一张表一个 DAO，只写 SQL
│   ├── models.h           实体结构体
│   ├── employeedao.*      员工
│   ├── processdao.*       工序（含 bag_process / order_detail 引用查询）
│   ├── bagdao.*           书包（含「已配单价工序数」聚合）
│   ├── bagprocessdao.*    书包×工序单价（按书包整组替换、按书包+工序查价）
│   ├── orderdao.*         订单（列表带明细数/合计金额聚合，合计用明细快照价）
│   ├── orderdetaildao.*   订单明细（含员工名/工序名/单价/小计的视图查询）
│   └── wagedao.*          工资核算取数（按月拉明细，带书包、快照单价与是否定价）
├── db/
│   ├── dbmanager.*        连接 + 建表 + 索引 + 轻量迁移（order_date、unit_price 快照）
│   └── transaction.*      RAII 事务（析构自动回滚）
├── service/               业务：校验、引用检查、事务编排
│   ├── serviceresult.h    所有 Service 共用的返回类型
│   ├── employeeservice.*
│   ├── processservice.*
│   ├── bagservice.*       书包 + 单价表（同一个事务）
│   ├── orderservice.*     订单 + 批量明细（单价必须存在，否则拒绝）
│   ├── wageservice.*      月度工资（按分累加、未定价单独暴露）
│   ├── monthcatalog.*     月份下拉候选（有记录的 ∪ 最近 12 个月）
│   └── chartworker.*      图表聚合子线程（自建 SQLite 连接）
└── ui/                    界面：只收集输入、弹窗、刷新表格
    ├── mainwindow.*
    ├── employeedialog.*
    ├── processdialog.*
    ├── bagdialog.*        书包名 + 单价表
    ├── orderdialog.*      订单头 + 明细表格
    └── chartpage.*        柱状图 + 饼图
```

分层规矩：**ui 不碰 dao、不开事务**；SQL 只在 dao；事务和校验只在 service。

---

## 二、构建与运行

### Qt Creator（推荐）

打开 `bagwage.pro`，Kit 选 `Desktop Qt 5.9.1 MinGW 32bit`，`Ctrl+B` 编译、`Ctrl+R` 运行。

### 命令行

```powershell
$env:BAGWAGE_QTDIR = "D:\Qt5.9.1\5.9.1\mingw53_32"
$env:BAGWAGE_MINGW = "D:\Qt5.9.1\Tools\mingw530_32"
$env:Path = "$env:BAGWAGE_QTDIR\bin;$env:BAGWAGE_MINGW\bin;" + $env:Path
cd C:\Users\ZMJJKK\Desktop\cpp\bagwage
qmake bagwage.pro
mingw32-make -j4
.\bagwage.exe
```

或者直接用 `build.bat`（编译）、`build.bat run`（运行）、`build.bat test`（自检）、`build.bat clean`（清理）。

> **工具链路径不再写死在脚本里。** `build.bat` / `package.bat` / `.vscode` 配置统一读两个环境变量：
> `BAGWAGE_QTDIR`（Qt kit 目录）和 `BAGWAGE_MINGW`（MinGW 工具链目录）。
> 脚本里保留了一处 `D:\Qt5.9.1\...` 作为默认值，本机不设也能直接跑；
> 换机器时只设变量、不改脚本。设置一次即可（新开终端生效）：
>
> ```bat
> setx BAGWAGE_QTDIR  "D:\Qt5.9.1\5.9.1\mingw53_32"
> setx BAGWAGE_MINGW  "D:\Qt5.9.1\Tools\mingw530_32"
> ```
>
> VS Code 里的 `${env:...}` 是启动时读取的，设完要重启 VS Code。

> `build.bat` 刻意只用 ASCII：cmd 按系统 OEM 代码页（936）解析批处理文件，
> 中文经错误解码后可能变成 `&` 或 `|`，把一行拆成两条命令（曾导致无限自我调用）。
> 修改这个文件时请不要加中文。另外，**带多行 `(...)` 块的批处理必须是 CRLF 换行**
> ——纯 LF 时 cmd 会把块拆错（`tools/build_ui_snapshot.bat` 实测踩过）；
> `build.bat` / `package.bat` 没有多行块，所以 LF 也能跑。

### 自检（改完代码先跑这个）

```powershell
.\bagwage.exe --selftest
```

**自检跑在临时库上**，跑完自动删除，绝不会往正式 `bagwage.db` 里插数据。
默认用 `%TEMP%\bagwage_selftest_<pid>.db`；**如果临时目录里 SQLite 打不开库**
（本机实测会报 `out of memory Error opening database`），会自动回退到程序目录建库、跑完删掉。
当前共 168 项检查，期望最后一行 `===== 结果：PASS 168 / FAIL 0 =====`，退出码 0。

`build.bat test` 会**先 qmake + mingw32-make，再跑自检**，不需要先手工 clean/build。

想手工指定库文件路径（比如拿一份测试数据练手）：

```powershell
$env:BAGWAGE_DB = "D:\test\demo.db"
.\bagwage.exe
```

### 界面快照（开发辅助）

窗口被遮挡、或程序跑在不可见桌面上时，用快照工具把指定页直接渲染成 PNG：

```bat
build.bat
tools\build_ui_snapshot.bat
set BAGWAGE_DB=C:\path\to\demo.db
tools\ui_snapshot.exe docs\shot.png 4 2025-11
```

参数是 `out.png [tabIndex] [yyyy-MM]`；tabIndex：0 员工 / 1 工序 / 2 书包 / 3 订单 / 4 工资 / 5 图表。
`BAGWAGE_DB` 不设就用程序目录的 `bagwage.db`，**别拿正式库试**。
`build_ui_snapshot.bat` 只编译 `tools\ui_snapshot.cpp` 并链接 `build.bat` 产出的 .o，
不参与 `bagwage.pro` 的正常构建。

---

## 三、⚠️ 几个必须知道的坑

### 1. PATH 里的 MSYS2 会抢 Qt 的 DLL

本机 `PATH` 里有 `C:\msys64\mingw64\bin`，里面有 **Qt 6.12** 的 DLL。直接运行 `bagwage.exe` 可能加载到 Qt 6 的 DLL，报 `0xC000007B` 闪退。

**解决**：运行前把 Qt 5.9.1 的 bin 放到 PATH 最前面（上面的命令和 `build.bat` 都这么做了），或用 Qt Creator 运行。

### 2. `.pro` 必须是 UTF-8 **无 BOM**

qmake 读到带 BOM 的 `.pro` 会直接报 `Unexpected UTF-8 BOM`。
PowerShell 的 `Set-Content -Encoding utf8` 在 5.1 会加 BOM，改 `.pro` 请用编辑器另存为「UTF-8 无 BOM」。

### 3. 32 位 + C++11

- 生成 32 位程序，不能链接 64 位库；
- g++ 5.3 只到 C++14，**代码按 C++11 写**，别用 `std::optional`、`std::filesystem`、结构化绑定。

### 4. QMessageBox 按钮中文要自己补一层

Qt 自带的 `qt_zh_CN.qm` **不含** `QPlatformTheme` 上下文的标准按钮文案，
只加载它的话确认框里还是英文 Yes/No。
`main.cpp` 里额外装了一个 `StandardButtonTranslator` 覆盖「是/否/确定/取消/关闭」。
**打包时别加 `--no-translations`**，否则连 `QMessageBox` 自己的中文也会丢。

### 5. 界面上「删除选中行」为什么不用表格的 currentRow

单价表 / 明细表的每个单元格都被 `QComboBox`、`QDoubleSpinBox` 占满，
点击落在控件上，`QTableWidget::currentRow()` 不会跟着变——曾导致「删除选中行」永远删最后一行。
现在的做法是给每行控件装 `eventFilter`，控件获得焦点/被点击时同步选中行。
**以后再加类似的「带控件表格」时记得照抄这个模式**。

---

## 四、已完成的功能

| 功能 | 状态 | 位置 |
|---|---|---|
| 6 张表 + 6 个索引，事务内建表 | ✅ | `db/dbmanager.cpp` |
| 老库自动补列（`orders.order_date`、`order_detail.unit_price`） | ✅ 幂等；快照列只在 `NULL` 时回填 | `db/dbmanager.cpp` |
| 外键约束 | ✅ 每个连接单独 `PRAGMA foreign_keys = ON` | `db/dbmanager.cpp` |
| RAII 事务（忘写 rollback 自动回滚） | ✅ 自检里验证了回滚与提交 | `db/transaction.*` |
| 员工 增/改/删/查 + 界面 | ✅ 删除时校验 `order_detail` 引用 | `service/employeeservice.cpp` |
| 工序 增/改/删/查 + 界面 | ✅ **两处**引用校验 | `service/processservice.cpp` |
| 书包 增/改/删/查 + 界面 | ✅ 删除时校验订单引用 | `service/bagservice.cpp` |
| 书包 × 工序 单价表 | ✅ 事务内整组替换，删掉的单价不会残留 | `service/bagservice.cpp` |
| 订单 + 批量明细 | ✅ 事务写入；明细单价必须已配置 | `service/orderservice.cpp` |
| **计件单价快照** | ✅ 保存明细时写入 `order_detail.unit_price`，之后调价不改历史 | `service/orderservice.cpp`、`db/dbmanager.cpp` |
| 订单列表（含合计金额） | ✅ 合计用明细快照价，无快照才回退 `bag_process` 现价 | `dao/orderdao.cpp` |
| **订单维度分页 + 员工筛选** | ✅ 一页 10 个订单，换页/筛选不重复不漏 | `dao/orderdao.cpp` |
| **月度工资核算** | ✅ 按分累加；缺单价单独列出、不计入总额 | `service/wageservice.cpp` |
| **工资构成按「工序 × 书包 × 单价」** | ✅ 每行满足「小计 = 数量 × 单价」，混合单价/调价后不再对不上 | `service/wageservice.cpp` |
| **月份下拉 + 空月份提示** | ✅ 有记录的月份 ∪ 最近 12 个月；空月份不显示「合计 0.00」 | `ui/mainwindow.cpp` |
| **月度统计图表** | ✅ 子线程聚合 + 柱状图/饼图，过期结果丢弃 | `service/chartworker.cpp`、`ui/chartpage.cpp` |
| 自检跑临时库 | ✅ 168 项（含界面与线程回归） | `selftest.cpp` |

**工序删除的引用校验（阶段①重点）**：

- 查 `bag_process`（哪些书包给它配了单价）——会列出书包名
- 查 `order_detail`（多少条计件明细用了它）
- 任意一处有引用就拒绝，提示里写清楚「被 2 款书包配了单价（书包A、书包B），且被 3 条计件明细使用」

只查一处就会漏拦，或者只看到数据库的英文报错。

**书包单价表的三个关键点（阶段②重点）**：

1. **整组替换**：保存时先 `DELETE FROM bag_process WHERE bag_id = ?`，再逐条插入。
   如果只用 `INSERT OR REPLACE`，用户删掉某道工序的单价后旧行会留在表里，继续参与工资计算。
2. **一个事务**：书包主表和单价子表在同一个 `Transaction` 里，子表写失败时书包本身也不会留下
   （自检里用触发器强制失败验证过）。
3. **删书包**：有订单引用就拦；没有引用则连带删除它的单价行（单价是书包自己的子数据）。

**订单分页的关键点（阶段④）**：

1. **分页粒度是订单，不是明细**：先 `SELECT DISTINCT order_id ... ORDER BY order_id DESC LIMIT ? OFFSET ?`
   拿到当页的 10 个订单 id，再用 `WHERE o.id IN (...)` 回查完整行。
   直接对 `order_detail` 分页会把一页变成 10 条明细。
2. **总数用 `COUNT(DISTINCT order_id)`**，按员工筛时同一订单多条明细只算一次。
3. **页码越界自动回退**：删掉最后一页的唯一订单、或筛选后页数变少时，
   界面会自动退到有效页，不会停在空页。
4. 分页状态（页码、每页 10、筛选员工）只存在 UI；Service 只返回 `{列表, 总数}`。

**月份下拉与空月份（阶段⑤补丁）**：

- 下拉 = 库里有记录的月份 ∪ 最近 12 个月（含本月），时间倒序。
  只列有数据的月份，「本月无计件记录」就永远看不到；
- 首次打开优先落在「最近一个真有数据的月份」，一个都没有才落到本月；
- 汇总为空时**清空合计标签**，不显示「合计 0.00 元 / 0 人」——
  「没有记录」和「工资是 0」是两件事。

**图表的四个关键点（阶段⑥）**：

1. **子线程自建连接**：`ChartWorker` 在 `compute()` 里 `addDatabase("chart_conn_N")`，
   先让 `QSqlQuery`、`QSqlDatabase` 依次离开作用域，再 `removeDatabase`，绝不借用主线程的 `"main"`。
2. **过期结果直接丢弃**：每次请求自增 `requestId`，`dataReady` 回来先比对，
   连点月份时只画最后一次。
3. **空数据不画图**：两张图都为空时显示「该月没有计件记录」，不去碰空容器。
4. **QChartView 的尺寸**：它继承 QGraphicsView，`sizeHint` 来自图表场景，会把页面撑得比窗口还宽/高。
   处理办法是设 `QSizePolicy::Ignored` + 显式的最大宽高，两张图上下堆叠。

> 注意：图表按**产量**统计，未配置单价的明细也算（活儿干了就是干了）；
> 工资页才是按「已定价」口径算钱，两者不一致是预期的。

---

## 五、打包（已完成）

双击或在命令行运行：

```powershell
cd C:\Users\ZMJJKK\Desktop\cpp\bagwage
package.bat
```

产物在 **`bagwage\dist\`**（28 个文件，约 32.7 MB）。
把这个文件夹整个拷到别的电脑，双击 `bagwage.exe` 即可运行，不需要装 Qt。
发行说明在 `dist\README.txt`（由 `dist-readme.txt` 复制，含使用顺序和常见问题）。

`package.bat` 做了五件事：

1. `qmake "CONFIG+=package"` + `mingw32-make`：package 配置**不带 console**，
   产物是 `Windows GUI` 子系统（没有黑框）；日常 `build.bat` 仍带 console，方便看 `--selftest` 输出。
2. 把 exe 拷到全新的 `dist\`（先清空），避免旧 DLL 残留。
3. `windeployqt --release --compiler-runtime --no-opengl-sw`：带上 Qt5 各 DLL、
   `platforms\qwindows.dll`、`sqldrivers\qsqlite.dll` 和 MinGW 运行时。
4. **补 `translations\qt_zh_CN.qm`**：`windeployqt` 在 Qt 5.9.1 上不会带中文翻译，
   不补的话确认框按钮会变回英文；同时删掉用不到的 `qsqlmysql / qsqlodbc / qsqlpsql` 驱动。
5. 复制 `dist-readme.txt` → `dist\README.txt`，并检查 `qwindows.dll / qsqlite.dll / qt_zh_CN.qm`
   三个关键文件是否都在，缺一个就报错退出（不会「假成功」）。

**已验证**：

- `bagwage.exe` 的子系统是 `Windows GUI`（开发版是 `Windows CUI`）；
- exe 内嵌多尺寸图标与版本信息（右键属性 → 详细信息可见 `BagWage 1.0.0.0`）；
- 在只保留 `C:\Windows\System32` 的 PATH 下，`dist\bagwage.exe --selftest` 退出码 0，
  正常启动后能建库、开窗口（截图见 `docs/app-running.png`）；
- 打包版弹确认框显示的是「是 / 否」。

**注意**：

- 数据库 `bagwage.db` 生成在 **exe 同目录**，所以整个文件夹要可写；放到 `Program Files` 会写不进去。
- 32 位程序，不能混进 64 位 DLL；验证时别把 `C:\msys64\mingw64\bin` 加进 PATH。
- 想清空数据重新演示：关掉程序，删掉目录里的 `bagwage.db`，再打开会自动重建空库。
- 图标改样式后先跑 `python tools\make_icon.py` 重新生成 `resources\app.ico`，再编译。

---

## 六、本次收尾修复记录

打包前做了一轮「能编译、能自检、能独立运行」的收尾，改动如下：

| 问题 | 修复 |
|---|---|
| `dao/bagprocessdao.h` 末尾缺 `#endif`，编译直接报 `unterminated #ifndef` | 补上结尾 |
| `build.bat` 直接写 `bagwage.exe`，在禁用「当前目录找 exe」的机器上找不到程序 | 改用 `%~dp0bagwage.exe` 绝对路径 |
| `package.bat` 把产物写到 `..\..\bagwage-dist`（工作区外），目录建不出来时 `pushd` 静默失败，`windeployqt` 把 DLL 全灌进源码目录 | 产物改到工程内 `dist\`；`pushd`、复制、关键插件缺失都显式报错，不再「假成功」 |
| 程序没有图标，exe 属性里也没有版本 | 新增 `bagwage.rc` + `resources/app.ico`（16~256 多尺寸），并 `setWindowIcon` |
| 员工表「姓名」被拉成几百像素宽；顶部库路径太长把「已建表」挤出窗口 | 固定列宽；信息条改短文案，完整路径放进 tooltip |
| 源码目录里残留一套 windeployqt 部署的 DLL / 插件 | 删除，并把这类文件写进 `.gitignore` |
| `hello.cpp` 末尾缺 `}` | 补上 |

---

## 七、按《修改操作指南》完善（2026-12-05）

针对桌面上的《需求清单.md》核查出的问题，逐条改完并跑通自检（**168 PASS / 0 FAIL**）。
详细改法与验证步骤见 `..\修改操作指南.md`，这里只列结论：

| 问题 | 处理 |
|---|---|
| 构建脚本把 Qt / MinGW 路径写死（违反需求七-3） | `build.bat`、`package.bat`、`.vscode` 四个配置统一改读 `BAGWAGE_QTDIR` / `BAGWAGE_MINGW`；脚本保留一处默认值，换机器只设变量 |
| 工资构成在混合单价时「小计 ÷ 数量」对不上「单价」 | 聚合键由「工序」改为「工序 × 书包 × 单价」，界面加「书包」列，每行都满足 `小计 = 数量 × 单价` |
| 改书包单价会改写历史工资 | 新增单价快照列 `order_detail.unit_price`：保存明细时写入当时单价，工资/订单合计/明细页都优先读快照；老库由 `ensureSchema` 自动补列并回填 |
| 占位页残留、`process.price` 语义不清 | 删掉 `placeholderpage.*` 和 `makePlaceholderPage()`；需求文档注明 `process.price` 只作参考、不参与计算 |

**快照的语义（写进需求文档了）**：单价在保存订单明细时固定；此后调整书包单价不会影响
已保存的明细。编辑订单走「删除旧明细 + 全量重插」，所以**编辑即按编辑时的单价重新快照**。
升级旧库时，`NULL` 快照会按升级时的现价回填一次——第一次升级相当于把历史统一到现价，
这一步不可逆，动库前先备份 `bagwage.db`。

新增的自检用例：

- `testWageBreakdownMixedBags()`：同一工序、两款书包（0.45 / 0.60）→ 构成 2 行，
  逐行校验 `小计 = 数量 × 单价`、两行之和等于汇总；
- `testPriceSnapshot()`：按 0.50 保存 → 改价 0.90 → 历史金额/明细页/订单合计仍是 0.50 →
  新单用 0.90 → 编辑后按 0.90 重算；
- `testSchema()` 增加 `order_detail.unit_price` 列检查，工资页用例增加「构成表 5 列」检查。

界面截图（`docs/`）：

- `app-wage-mixed-prices.png`：同一道工序做了两款书包，构成拆成 3 行
  （单肩包B 240×0.60、双肩包A 290×0.45、剪线 240×0.25），每行都满足
  「数量 × 单价 = 小计」，三行之和 334.50 等于左侧汇总；
- `app-wage-snapshot-proof.png`：之后把书包A 的缝纫单价从 0.45 改成 0.90 再拍一张，
  数字与上一张**完全一致**——工资读的是明细快照，不是书包现价。
