# 原生桌面版的模块和数据流

桌面应用和中继服务是两个可独立构建的进程。Qt 负责操作和展示，应用层协调用户动作，客户端核心负责收发和本地状态。双方通过 WebSocket 传递协议帧。部署公网服务时使用 WSS 和设备验证。

## 从哪里开始读

| 任务 | 入口 | 下一步 |
| --- | --- | --- |
| 启动桌面客户端 | `python -m src.gui` | `gui/app.py` 创建登录窗口和工作线程 |
| 修改发送操作 | `gui/main_window.py` | `application/session.py` 分发，`application/actions.py` 调用引擎 |
| 修改消息显示或搜索 | `gui/history.py`、`gui/sidebar.py` | `application/queries.py` 读取本地记录，按私密等级生成摘要 |
| 维护聊天和附件 | `client_core/engine.py` | `client_core/transport.py`、`transfers.py`、`media.py` |
| 维护服务端 | `python -m src.native_service` | `server.py` 分发给账号、群组、附件和社交处理器 |
| 本机调试或使用命令行 | `python -m src.server`、`python -m src.client` | 回环服务和终端入口，参数见各自的 `--help` |

文件路径默认相对 `src/`。安装包和服务端的具体构建命令见[构建说明](build-native.md)。

## 目录

```text
src/
├── gui/                         原生窗口、交互和系统多媒体
│   ├── app.py · login_dialog.py  登录和窗口生命周期
│   ├── main_window.py           组装页面、响应用户动作
│   ├── engine_worker.py         Qt 信号、线程安全的命令队列
│   ├── list_views.py            消息、会话和联系人共用的列表基类
│   ├── history.py · sidebar.py   历史行索引、会话排序与筛选
│   ├── chat_view.py · people.py  消息和联系人展示
│   ├── app_pages.py · moments.py 好友与群申请、朋友圈
│   └── audio_devices.py · playback.py · media_viewer.py
│                                录音、播放、图片和视频窗口
├── application/                 桌面应用逻辑，不依赖 Qt
│   ├── config.py · diagnostics.py  连接配置和服务检查
│   ├── session.py               会话生命周期、重连和事件回传
│   ├── actions.py               发送、好友、群组、资料等操作
│   └── queries.py               窗口快照、历史和搜索
├── client_core/                 客户端业务和本机存储
│   ├── engine.py · conversations.py  会话、消息与重试
│   ├── group_history.py          群状态验签、补齐历史与去重
│   ├── group_invites.py          群主本机的逐轮审批与签名授权
│   ├── device.py · transport.py  设备签名、请求匹配和推送
│   ├── transfers.py · media.py   分片传输、缓存、预览和导出
│   ├── calls.py · feed.py       通话控制和朋友圈刷新
│   └── store.py · schema.py · vault.py  本地数据访问、迁移和保险库
├── desktop_profile.py           连接资料、账号路径和系统凭据
├── prekeys.py · x3dh.py · double_ratchet.py · protocol.py
│                                客户端密钥协商、会话加密和编解码
├── attachments.py · call.py · voice.py  附件、通话和语音数据处理
├── shared/                      两端共用的协议与公开数据校验
│   ├── wire.py · frames.py      JSON 消息、分片和通话帧
│   └── device.py · verification.py · endpoint.py
│                                设备证明、预密钥验签和服务地址
├── groups.py · social.py · pio.py  群状态、社交字段和跨平台文件读写
├── native_service.py · server.py   服务启动、连接与消息路由
├── social_api.py                好友、隐私、资料和朋友圈接口
├── backend/                     仅服务端使用
│   ├── accounts.py · devices.py  注册登录、预密钥、在线状态和设备授权
│   ├── groups.py · blobs.py     群成员流程和密文分片
│   └── store.py · schema.py     服务端数据访问和迁移
├── client.py · terminal.py · ui.py  命令行入口、命令解析和终端展示
└── store.py · device.py         旧导入路径的兼容层
```

## 一次发送经过哪些模块

1. 窗口用 `EngineWorker.submit` 把命令放入队列。工作线程把事件交给 `DesktopSession`。窗口通过信号接收结果，不持有数据库连接或 WebSocket。
2. `actions.send_message` 将文本、语音、文件等交给 `ChatEngine`。客户端在本地维护会话与重试状态。`RequestChannel` 统一分配请求编号、匹配应答、分发推送并处理超时。
3. `ChatServer` 核对已登录的连接和收件权限。在线时转发密文信封，离线时排队。`accepted` 表示中继已接受发送请求，不能据此推断收件人已经阅读。
4. 接收端处理信封并更新本地历史。`queries` 为窗口生成快照，`SessionEvents` 将数据交回 Qt。发送成功后，即使刷新预览失败，也不会把该消息改为发送失败。

## 群状态与离线收件

- 第一份群状态只包含创建者。服务端用第 1 版的签署人识别群主。成员按姓名排序，排序和后续历史版本的签署人都不改变群主身份。
- 建群和群主邀请视为群主已同意。普通成员邀请时，群主与受邀人各自在自己的设备上决定，两人可按任意顺序处理。自行申请入群视为申请人同意，也须群主审批。任意一方拒绝就结束本轮。
- 每轮邀请使用独立的 `invite_id`。服务端根据登录身份分别更新 `owner_approved` 和 `invitee_accepted`。邀请须由群内好友发出，群主审批时无需再与对方加好友。服务端只向参与者提供对应的邀请、审批和进度信息。
- 两个条件满足后，只有群主客户端能签署新名单。群主离线时保留名额，待上线同步。离线通知只触发查询，本机签署授权与群名、目标账号、邀请编号绑定。本机没有匹配记录时须再次确认。
- 提交名单前服务端核对签名人、前一版名单、双方同意状态、邀请编号与好友关系。消费本轮批准、写入成员与新增签名记录在同一个事务中完成，之前不向申请者投递群聊内容。
- 首次启动新版服务自动迁移旧邀请。旧版普通成员批准的未完成申请仍需群主同意。历史成员和已签名的状态链保持原样。处理邀请需要同时更新客户端和服务端，缺少本轮编号的旧请求不会生效。
- 这项审批依赖服务端正确记录登录用户的决定。群主签署的是新名单，成员不能从该签名单独验证受邀人的同意。
- 客户端把本机签名、收到的群更新和补拉的记录交给 `GroupHistory`。接收的状态先验证签名和前后关系。只保存新增的连续版本，名单与版本一起提交，成功后更新内存。
- 中继发送期间如果接收方重新登录，转发逻辑会尝试新连接。清理旧连接时核对连接对象。聊天信封和群通知可以排队，实时音频只在线转发。

## 文件、隐私和缓存

- 文件分片和普通请求共用请求匹配逻辑。下载普通文件先写入同目录临时文件，校验通过后再替换目标。缓存媒体先暂存密文，再按顺序验证分片和摘要。接收记录与已记账标记一并写入本地库，收尾确认失败可单独重试。
- 语音发送从内存编码到加密分片。视频播放可能生成本机临时明文，关闭时尝试清理，文件仍被系统占用时会延后重试。用户主动导出的文件由用户自行保管。
- 私密会话不提供列表正文摘要、全局正文搜索结果或自动媒体缩略图。朋友圈正文、图片和互动信息由服务端保存并依据好友关系与可见性筛选，和私聊密文的处理方式不同。
- 新媒体元数据写入 `media_meta`，读取时兼容旧的 `file_cache`。原有表和用户数据保留。

## 迁移旧调用

| 旧位置 | 新代码使用的位置 |
| --- | --- |
| `src.client.ChatEngine` | `src.client_core.engine.ChatEngine` |
| `src.store.ClientStore`、`src.store.ServerStore` | 分别从 `src.client_core.store` 和 `src.backend.store` 导入 |
| `src.device` | 签名用 `src.client_core.device`，公共校验用 `src.shared.device`，额外账号授权用 `src.backend.devices` |
| `ChatEngine.status_line()` | 终端使用 `src.terminal.status_line(engine)` |
| `gui.engine_worker` 内的业务分支 | `application.session`、`application.actions`、`application.queries` |

旧版 `src.client`、`src.store`、`src.device` 保留常用导入入口。内部辅助方法不作为兼容接口。已移除未使用的文件投递界面辅助代码，未删除旧表。

原先直接调用 `save_group`、`save_group_state` 等方法分步写库的内部脚本，需要改用客户端的 `GroupHistory.commit` 或服务端的 `create_invited_group`、`admit_group_member`。这些存储入口只接收业务层已经验证的状态。

## 后续改动如何保持分离

在仓库根目录执行 `python scripts/check_architecture.py`。脚本只使用标准库，静态检查运行时导入、循环依赖、两端的依赖方向及打包清单。

- 新的窗口动作经由应用层调用客户端逻辑。Qt 依赖留在 `gui/`，核心代码通过普通 Python 数据、回调和异步接口对外提供服务。
- 新的服务端处理器在鉴权后显式注册。服务端不导入本地保险库、设备私钥签名、桌面界面或命令行兼容层。公共模块不反向引用客户端或服务端。
- 服务端依赖变化时更新 [deploy/package_server.py](../deploy/package_server.py)。桌面程序冻结和成品检查共用 [desktop/bundle_policy.py](../desktop/bundle_policy.py)。更新服务程序要使用完整的新代码包，持久化状态目录继续单独保留。

静态检查不能覆盖动态加载、真实联网、数据迁移和界面交互。发布前的运行验证见[构建说明](build-native.md)。
