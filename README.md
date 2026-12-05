# cpp-Learning

C/C++ 学习与课程设计工作区。

## 项目

| 目录 / 文件 | 说明 |
|---|---|
| [`bagwage/`](bagwage/) | 书包生产记账系统（Qt 5.9.1 / MinGW 5.3 32 位 / SQLite） |
| [`bagwage/dist/`](bagwage/dist/) | 可直接双击运行的发布包（无需安装 Qt） |
| [`bagwage/bagwage-1.0-win32.zip`](bagwage/bagwage-1.0-win32.zip) | 发布包压缩版，方便拷贝 |
| [`hello.cpp`](hello.cpp) | 最小 C++ 示例 |
| [`build-msvc-hello/`](build-msvc-hello/) | MSVC 单文件编译示例 |
| [`开发环境说明.md`](开发环境说明.md) | 本机工具链、编译方式、VS Code 配置 |

## bagwage 快速开始

```powershell
cd C:\Users\ZMJJKK\Desktop\cpp\bagwage
build.bat test      # 编译 + 168 项自检
build.bat run       # 启动界面
package.bat         # 重新生成 dist\ 发布包
```

构建脚本不写死工具链路径，统一读 `BAGWAGE_QTDIR`（Qt kit）和 `BAGWAGE_MINGW`（MinGW）两个环境变量，
脚本里保留了一处 `D:\Qt5.9.1\...` 默认值，换机器时只设变量即可。详见
[`开发环境说明.md`](开发环境说明.md) 第二节。

详细设计、踩坑记录和打包说明见 [`bagwage/README.md`](bagwage/README.md)。

## 直接运行

双击 `bagwage\dist\bagwage.exe`。第一次启动会在 exe 同目录创建 `bagwage.db`；
整个 `dist` 文件夹可以拷到任何 Windows 电脑，不需要安装 Qt。
