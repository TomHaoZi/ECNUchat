# ECNUchat 局域网文字聊天

电脑作为主机，手机和电脑连接同一 Wi-Fi，也可以让它们都连到另一台手机开的热点。所有设备打开同一个局域网 HTTPS 地址。主机开机并保持联网时可以转发消息，密钥由各设备的浏览器生成并保存在该浏览器中。

## 启动与配对

在此工作树根目录打开 PowerShell。第一次准备专用环境时运行以下两行。已准备好的环境可以直接启动。

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install cryptography
```

1. 运行 `.\v2\lan\Start-Lan.ps1`，保持窗口打开。终端显示主机地址、公用证书路径和 SHA-256 指纹。若有多张活动网卡，使用 `-Address 192.168.x.x` 指定电脑连接 Wi-Fi 或热点的实际 IPv4 地址。默认端口为 8443，按 Ctrl+C 可停止前台运行的服务。
2. 当面或通过可信渠道传送终端所列的 **ECNUchat-LAN.cer**，核对指纹后安装。Windows 可导入当前用户的“受信任的根证书颁发机构”。iPhone 安装描述文件后，在“设置 → 通用 → 关于本机 → 证书信任设置”启用该证书的完全信任。Android 在系统设置搜索“安装 CA 证书”，选择此文件，再用 Chrome 访问。CA 签名私钥只在签发时存在于内存中。服务端的 `server.key` 只保存在主机上。
3. 用自己的设备打开主机打印的 **https** 地址。新用户点 **注册账号**，设置用户名和密码，点 **注册并登录**。浏览器首次自动生成设备密钥。已有用户名和设备密码的用户直接点 **登录**。曾在旧版启用过设备的用户须在原浏览器登录，以便用原来的密钥签名。要给同一用户名增加设备，主机可运行 `.\v2\lan\Start-Lan.ps1 -Invite alice -ChoosePassword` 签发独立的设备密码，好友需核验这台设备的新邀请。
4. 双方点右上角 **＋**，选 **复制我的邀请**，当面交换或通过可信渠道发送，粘贴对方的邀请后点 **核验并添加**。在列表点好友头像即可聊天。电脑左右分栏，手机可用会话左上角箭头返回列表。**菜单 → 设置 → 退出登录** 会结束当前登录会话，保留本机密钥和历史。密钥与消息仍保存在浏览器的网站数据中。
5. 发送时对好友的每台已核验设备分别加密。会话右上角 **更多** 可以查看指纹、核验新设备或发起语音通话。接收方离线时，主机将密文暂存在 SQLite。重新打开同一浏览器、同一地址后，等待自动收取或点 **菜单 → 设置 → 收取消息**。沿用当前中继的“取出即删除”语义，领取后、保存前退出浏览器仍可能丢失该批消息。

主机运行数据位于 `%LOCALAPPDATA%\ECNUchat-LAN`。每个 IP 使用独立证书，服务证书有效期为 180 天。主机 IP 改变时，重新启动并在设备上信任新地址对应的证书。浏览器按站点隔离密钥，新地址须重新注册和核验。暂时试用完毕可从设备受信任证书列表移除本次证书。

## 手机访问故障

若服务在后台运行，可从工作树根目录执行 `.\v2\lan\Start-Lan.ps1 -StopServer -Address 192.168.0.105` 停止原地址上的主机，再用启动命令恢复。替换为本次启动使用的 IP。

手机上看到带“登录”和“注册账号”的中文网页，表示已经连到主机。证书报错时检查地址、证书和系统信任设置。连接超时通常需要检查 Wi-Fi 是否禁止设备互访，以及 Windows 入站规则。连接同一手机热点可用于排除宿舍路由器的客户端隔离。

需要 Windows 防火墙例外时，以下命令在管理员 PowerShell 中运行。将 IP 和网卡名替换为实际 Wi-Fi 接口。规则限定本机地址、该网卡、同一子网和 TCP 8443。试用结束时可移除该规则。

```powershell
New-NetFirewallRule -Name ECNUchat-LAN-8443 -DisplayName 'ECNUchat LAN 8443' -Direction Inbound -Action Allow -Protocol TCP -LocalPort 8443 -LocalAddress 192.168.0.105 -RemoteAddress LocalSubnet -InterfaceAlias 'WLAN'
```

移除时运行 `Remove-NetFirewallRule -Name ECNUchat-LAN-8443`。

## 界面来源

局域网网页按 `wuzelin-try` 提交 `5e9f8ad` 的桌面源码适配。会话分栏、窄屏返回和侧栏菜单来自 `src/gui/main_window.py`，三套主题来自 `src/gui/theme.py`，头像与表情面板来自 `src/gui/widgets.py`。局域网版通过“更多”查看身份指纹和拨打语音通话；朋友圈和文件入口显示为灰色。收取消息与主题切换在“菜单 → 设置”。

## 模块边界与验证

LAN 主机负责 HTTPS、静态资源和每台设备的登录授权，只调用 `Relay` 的业务方法。密码模块负责建链、每条消息的加解密和回执验证。浏览器从同源的已认证页面取得自己的设备编号，为该设备单独保存会话。传统回环入口和局域网入口使用不同端口及数据库。

在已安装 Chrome 或 Edge 的 Windows 电脑上，可独立复跑以下测试。`ECNU_LAN_TEST_IP` 可设为本机当前 Wi-Fi 的 IPv4 地址，默认使用回环地址。浏览器测试只信任临时测试服务器的证书公钥。另一个 TLS 客户端按 CA 和地址验证同一证书。

```powershell
.\.venv\Scripts\python.exe -m pip install pytest playwright websockets
node --test v2/tests/test_pq_references.js
.\.venv\Scripts\python.exe -m pytest -q v2/lan/test_host.py
```
