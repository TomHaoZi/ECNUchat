# ECNUchat 局域网文字聊天

电脑作为主机，手机和电脑连接同一 Wi-Fi，也可以让它们都连到另一台手机开的热点。所有设备打开同一个局域网 HTTPS 地址。主机开机并保持联网时可以转发消息，密钥由各设备的浏览器生成并保存在该浏览器中。

## 启动与配对

在此工作树根目录打开 PowerShell。第一次准备专用环境时运行以下两行。已准备好的环境可以直接启动。

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install cryptography
```

1. 运行 `.\v2\lan\Start-Lan.ps1`，保持窗口打开。终端显示主机地址、公用证书路径和 SHA-256 指纹。若有多张活动网卡，使用 `-Address 192.168.x.x` 指定电脑连接 Wi-Fi 或热点的实际 IPv4 地址。默认端口为 8443，按 Ctrl+C 可停止前台运行的服务。
2. 在第二个 PowerShell 窗口运行 `.\v2\lan\Start-Lan.ps1 -Invite alice -ChoosePassword`，按提示输入自己选的设备密码。把 `alice` 换成你想用的用户名。省略 `-ChoosePassword` 时主机会生成随机密码。每台设备各用一组登录凭据，同一用户名下的不同设备要选不同的密码。
3. 当面或通过可信渠道传送终端所列的 **ECNUchat-LAN.cer**，核对指纹后安装。Windows 可导入当前用户的“受信任的根证书颁发机构”。iPhone 安装描述文件后，在“设置 → 通用 → 关于本机 → 证书信任设置”启用该证书的完全信任。Android 在系统设置搜索“安装 CA 证书”，选择此文件，再用 Chrome 访问。CA 签名私钥只在签发时存在于内存中。服务端的 `server.key` 只保存在主机上。
4. 各设备打开主机打印的 **https** 地址，在浏览器登录框输入各自的用户名和设备密码。点 **Register** 生成本机聊天密钥，再点 **Copy my invite** 交换设备邀请。双方通过可信渠道核对指纹，将邀请粘贴到 **Add friend** 并确认。选中对方后即可发送。服务器登录密码和应用内的好友邀请用途不同。
5. 发送时对好友的每台已核验设备分别加密。接收方离线时，主机将密文暂存在 SQLite。重新打开同一浏览器、同一地址后，等待轮询或点 **Fetch inbox now**。沿用当前中继的“取出即删除”语义，领取后、保存前退出浏览器仍可能丢失该批消息。

主机运行数据位于 `%LOCALAPPDATA%\ECNUchat-LAN`。每个 IP 使用独立证书，服务证书有效期为 180 天。主机 IP 改变时，重新启动并在设备上信任新地址对应的证书。浏览器按站点隔离密钥，新地址须重新注册和核验。暂时试用完毕可从设备受信任证书列表移除本次证书。

## 手机访问故障

若服务在后台运行，可从工作树根目录执行 `.\v2\lan\Start-Lan.ps1 -StopServer -Address 192.168.0.105` 停止原地址上的主机，再用启动命令恢复。替换为本次启动使用的 IP。

手机浏览器出现设备登录框表示已经连到主机。证书报错时检查地址、证书和系统信任设置。连接超时通常需要检查 Wi-Fi 是否禁止设备互访，以及 Windows 入站规则。连接同一手机热点可用于排除宿舍路由器的客户端隔离。

需要 Windows 防火墙例外时，以下命令在管理员 PowerShell 中运行。将 IP 和网卡名替换为实际 Wi-Fi 接口。规则限定本机地址、该网卡、同一子网和 TCP 8443。试用结束时可移除该规则。

```powershell
New-NetFirewallRule -Name ECNUchat-LAN-8443 -DisplayName 'ECNUchat LAN 8443' -Direction Inbound -Action Allow -Protocol TCP -LocalPort 8443 -LocalAddress 192.168.0.105 -RemoteAddress LocalSubnet -InterfaceAlias 'WLAN'
```

移除时运行 `Remove-NetFirewallRule -Name ECNUchat-LAN-8443`。

## 模块边界与验证

LAN 主机负责 HTTPS、静态资源和每台设备的登录授权，只调用 `Relay` 的业务方法。密码模块负责建链、每条消息的加解密和回执验证。浏览器从同源的已认证页面取得自己的设备编号，为该设备单独保存会话。传统回环入口和局域网入口使用不同端口及数据库。

在已安装 Chrome 或 Edge 的 Windows 电脑上，可独立复跑以下测试。`ECNU_LAN_TEST_IP` 可设为本机当前 Wi-Fi 的 IPv4 地址，默认使用回环地址。浏览器测试只信任临时测试服务器的证书公钥。另一个 TLS 客户端按 CA 和地址验证同一证书。

```powershell
.\.venv\Scripts\python.exe -m pip install pytest playwright websockets
node --test v2/tests/test_pq_references.js
.\.venv\Scripts\python.exe -m pytest -q v2/lan/test_host.py
```
