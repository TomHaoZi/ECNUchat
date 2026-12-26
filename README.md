# ECNUchat 桌面内测版

在 Windows 和 macOS 上直接打开的原生 Qt 聊天客户端。两台电脑可以连接同一个公网服务，分别注册、添加好友、私聊、发语音和文件、创建群聊。客户端不加载网页，也不需要安装 Python。

**[下载交互代码树 · HTML](https://github.com/TomHaoZi/ECNUchat/releases/download/v0.9.9/ECNUchat-0.9.9-CodeTree.html)**　[按模块在线阅读](docs/code-tree/README.md)　[查看 HTML 文件](docs/code-tree/tree.html)

打开下载的文件，点「群聊审批」看邀请流程，或按 Ctrl + K 搜索函数名和中文说明。点击函数可以直接查看源码。

![原生聊天窗口，使用虚构会话演示布局](docs/native/chat.png)

[安装与账号说明](docs/desktop.md) · [构建和部署](docs/build-native.md) · [模块结构与依赖](docs/architecture.md) · [登录页](docs/native/login.png) · [窄窗口](docs/native/compact.png)

## 第一次使用

1. 向管理员取得适合电脑的安装包。Windows x64 双击 MSI。macOS 14 或更新系统打开对应的 DMG，把 ECNUchat 拖入「应用程序」。
2. 若出现「连接 ECNUchat」，选择管理员提供的 `connection.ecnuchat`，另行核对服务地址和证书指纹。已配好服务器的安装包会直接显示创建账号页面。
3. 输入用户名和本机口令。首次注册免邀请码。以后从本机账号列表选择账号，输入口令登录。
4. 点击「联系人」，搜索对方的用户名，发送好友申请。对方同意后即可聊天。点会话顶部的锁查看身份指纹。

![首次创建账号](docs/native/register.png)

登录和注册页使用华东师范大学普陀校区[理科大楼与丽娃河的校园插画](docs/native/campus.md)。插画随客户端安装。竖向窗口会在表单上方展示插画，空间不足时会优先保留表单。

**请保留本机密钥和账号数据。** 账号绑定当前系统用户的设备密钥，口令用于本地解锁。当前不支持换机恢复、忘记口令找回或多台电脑共用同一账号。第二个账号需要管理员为这台设备和指定的新用户名签发单次授权码。

## 功能与代码

```text
ECNUchat/
├── src/
│   ├── gui/                           Qt 窗口、页面、音视频与交互
│   ├── application/                   登录、重连、命令和查询
│   ├── client_core/                   客户端会话、传输、媒体和本地库
│   ├── prekeys.py · x3dh.py · double_ratchet.py  密钥协商和会话加密
│   ├── shared/                        共同协议、帧格式和公开数据校验
│   ├── native_service.py · server.py  中继服务入口和请求路由
│   └── backend/                       账号、群、密文附件和服务端库
├── desktop/                           Windows、macOS 打包和成品检查
├── deploy/                            服务程序打包、部署和授权工具
├── scripts/check_architecture.py      依赖方向、循环引用和打包清单检查
├── tests/                             隔离的测试服务和原生界面测试
└── docs/                              安装、架构、维护和界面截图
```

详细的[模块树、消息流程和旧入口对照](docs/architecture.md)可用于定位改动。开发时在项目根目录运行 `python scripts/check_architecture.py`，无需打开应用或连接服务器。

本分支从原生桌面代码独立演进。旧版技术说明保留在 [README-classic.md](README-classic.md)，历史实验保留在 `v2/`，均不进入桌面安装包或公网服务。旧网页的账号、缓存和聊天记录不迁入新版。内测版本没有经过独立安全审计，实验数据和历史截图不能代表本版本的实测结果。
