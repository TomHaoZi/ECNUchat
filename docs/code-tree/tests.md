# 测试用例与辅助工具

[全部目录](README.md) · [交互版 HTML](https://github.com/TomHaoZi/ECNUchat/releases/download/v0.9.9/ECNUchat-0.9.9-CodeTree.html) · 28 个文件，276 处函数定义

行号从 1 开始。匿名函数的行号后附列号，方便区分同一行的多个回调。

~~~text
ECNUchat/
└── tests/  —  自动化用例与测试辅助工具  (28 个文件 | 276 处函数)
    ├── __init__.py  —  将测试目录声明为可导入的包  (无函数定义)
    ├── conftest.py  —  准备测试环境并处理 Windows 平台差异  (2 处函数)
    │   ├── pytest_ignore_collect()  [L16]  —  根据平台或运行条件决定是否收集特定测试文件
    │   └── pytest_collection_modifyitems()  [L23]  —  在收集后按环境标记需要跳过或单独启用的用例
    ├── large_file.py  —  创建用于大文件边界测试的稀疏文件  (1 处函数)
    │   └── large_test_file()  [L6]  —  构造指定逻辑大小的测试文件，用于验证大文件限制
    ├── test_attachments.py  —  验证分片交换、内容篡改、文件摘要和大小边界  (5 处函数)
    │   ├── test_roundtrip_and_history_omits_key()  [L26]  —  检查分片往返可恢复内容且历史正文不泄露文件密钥
    │   ├── test_tamper_swap_and_digest()  [L49]  —  检查分片修改、交换次序及整文件摘要不符时的处理
    │   ├── test_over_8gib_is_rejected()  [L78]  —  验证超过 8 GiB 上限的文件被拒收
    │   ├── test_video_cache_roundtrip_hides_plaintext()  [L99]  —  确认本机视频密文缓存可还原且不直接保存明文
    │   └── test_stream_roundtrip_and_blob_frame_fits()  [L141]  —  验证流式分片往返及编码后的帧大小限制
    ├── test_call.py  —  覆盖语音信令、音频帧和中继转发  (8 处函数)
    │   ├── test_call_frames_reject_tampering_and_direction_mixups()  [L30]  —  验证修改后的音频帧及错误方向的帧不能被接受
    │   ├── invite_key()  [L82]  —  从测试邀请材料中取出通话所用的密钥
    │   ├── test_encrypted_call_is_relayed_not_stored()  [L86]  —  检查通话帧仅由中继实时转发且不进入离线存储
    │   ├── _wait_phase()  [L90]  —  等待通话状态进入指定阶段，超时时结束用例
    │   ├── _bodies()  [L105]  —  收集测试产生的消息正文用于核对
    │   ├── _call()  [L109]  —  运行两端呼叫、接听、音频收发及结束的异步场景
    │   └── class _LogGrab  [L257]  —  捕获并检查通话测试的日志
    │       ├── __init__()  [L258]  —  初始化用于收集测试日志的处理器
    │       └── emit()  [L262]  —  捕获一条服务日志供后续检查
    ├── test_desktop_access.py  —  用隔离中继验证桌面设备注册和额外账号绑定  (7 处函数)
    │   ├── test_device_bound_accounts_and_one_use_exception()  [L17]  —  检查每台设备的默认账号限制以及例外授权的单次使用
    │   ├── run_enrollment()  [L21]  —  执行注册、绑定和额外账号授权的异步流程
    │   │   ├── account()  [L31]  —  为设备注册场景建立指定测试账号
    │   │   ├── λ@46:34  [L46:34]  —  确认收到内容为 native one 的测试消息
    │   │   └── λ@78:36  [L78:36]  —  确认收到内容为 native two 的测试消息
    │   ├── test_device_proof_is_for_one_message_and_challenge()  [L90]  —  确认设备签名只匹配原始请求和本次挑战
    │   └── test_expired_or_rolled_back_authorization_does_not_grant_access()  [L112]  —  检查已过期或由回滚撤销的授权不能用于新增账号
    ├── test_double_ratchet.py  —  验证普通双棘轮、乱序收取和重放处理  (11 处函数)
    │   ├── _bootstrap()  [L29]  —  为两端建立可进行模拟收发的初始棘轮会话
    │   ├── test_roundtrip_three_each_way()  [L46]  —  确认双方各发三条后均能正确恢复消息
    │   ├── test_same_dh_pub_two_messages_different_mk()  [L66]  —  检查同一发送链复用公钥时每条消息仍有不同密钥
    │   ├── test_dh_ratchet_increments_after_reply_and_mk_changes()  [L76]  —  检查收到回复后发生 DH 换链且消息密钥改变
    │   ├── test_out_of_order_still_decrypts()  [L102]  —  以不同于发送的次序交付消息并检查解密结果
    │   ├── test_late_old_chain_message_uses_pn_cache_after_dh_ratchet()  [L114]  —  换链后投递旧链迟到消息，检查上一链长度产生的缓存
    │   ├── test_replay_rejected()  [L127]  —  重复投递已处理消息，确认触发重放拒收
    │   ├── test_gcm_fails_on_flipped_byte()  [L135]  —  修改密文字节，检查 GCM 拒绝且有效原包仍可解密
    │   ├── test_forged_new_dh_header_does_not_advance_state()  [L150]  —  验证未通过认证的新报头不会改变原会话
    │   ├── test_skip_more_than_40_rejected()  [L171]  —  检查要求跳过超过 40 条消息时触发窗口限制
    │   └── test_skip_exactly_40_then_decrypt()  [L183]  —  检查恰好跳过 40 条时仍可恢复消息
    ├── test_e2e.py  —  覆盖登录、私聊、群发、离线补投和拒收异常消息  (19 处函数)
    │   ├── wait_pred()  [L21]  —  在限定时间内等待异步条件满足
    │   ├── engine()  [L33]  —  为指定测试账号构建独立聊天引擎
    │   ├── make_friends()  [L37]  —  让两个测试用户建立好友关系
    │   ├── accept_group()  [L42]  —  完成测试成员接受群邀请的必要步骤
    │   ├── test_e2e_chat_group_tamper_and_offline()  [L58]  —  启动覆盖私聊、群聊、异常信封和离线恢复的端到端场景
    │   └── _e2e()  [L62]  —  运行测试中继与多个账号，依次检查投递、拒收和重启结果
    │       ├── λ@100:38  [L100:38]  —  等待 Bob 收到 Alice 的第一条问候
    │       ├── λ@111:40  [L111:40]  —  等待 Alice 收到 Bob 的回复
    │       ├── λ@117:40  [L117:40]  —  匹配 Carol 收到的私聊正文
    │       ├── λ@119:40  [L119:40]  —  匹配 Alice 收到的 Carol 回信
    │       ├── λ@122:38  [L122:38]  —  等待 Bob 收到同一会话的第二封信
    │       ├── λ@129:38  [L129:38]  —  确认再次投递同一信封触发重放拒绝
    │       ├── λ@136:38  [L136:38]  —  检查修改后的信封被重放检查或 GCM 认证拒绝
    │       ├── λ@146:37  [L146:37]  —  确认 Bob 收到群发问候
    │       ├── λ@147:39  [L147:39]  —  确认 Carol 也收到同一条群发问候
    │       ├── λ@155:37  [L155:37]  —  等待 Bob 收到属于三人组的事件
    │       ├── λ@158:38  [L158:38]  —  确认新成员 Dave 收到入群后的新消息
    │       ├── λ@181:34  [L181:34]  —  筛选群状态校验错误
    │       └── λ@203:38  [L203:38]  —  确认 Bob 重连后能够收到离线消息
    ├── test_file_e2e.py  —  验证加密文件上传、群隔离、重试及离线下载  (18 处函数)
    │   ├── test_file_upload_group_tamper_offline_and_retry()  [L29]  —  运行附件上传、群交付、异常数据、离线和重试的集成测试
    │   ├── _all()  [L33]  —  创建独立中继及客户端，按顺序执行附件测试场景
    │   ├── _capture_server_log()  [L70]  —  捕获中继日志，检查附件敏感信息是否出现在日志中
    │   ├── _roundtrip_and_blind()  [L79]  —  检查收件内容一致、服务端不可直接读取正文以及文件上限
    │   │   ├── capture()  [L83]  —  观察服务端实际收到的附件信封以供断言
    │   │   └── λ@93:33  [L93:33]  —  等待 Bob 收到带附件元数据的文件消息
    │   ├── _group_isolation()  [L137]  —  核对不同群成员的文件交付范围和收件权限
    │   │   ├── capture()  [L144]  —  记录群发中逐个投递的信封供收件人核对
    │   │   ├── λ@153:9  [L153:9]  —  匹配 Bob 的同名群附件 same.txt
    │   │   └── λ@159:9  [L159:9]  —  匹配 Carol 的同名群附件 same.txt
    │   ├── _retry_does_not_ratchet_twice()  [L175]  —  检查重试使用原始待发内容而不重复推进棘轮
    │   │   ├── λ@177:26  [L177:26]  —  等待用于建立初始会话的消息
    │   │   ├── flaky()  [L182]  —  模拟一次临时投递失败来触发附件重试
    │   │   └── λ@205:9  [L205:9]  —  匹配重试发送后的 retry.txt 附件
    │   ├── _video_cache()  [L212]  —  核验视频密文缓存、本机播放与保存行为
    │   │   └── λ@223:9  [L223:9]  —  等待视频附件 clip.mp4 到达
    │   └── _offline_tamper_and_delivery()  [L271]  —  在离线投递时检查异常分片和后续正常附件的处理结果
    │       └── λ@306:13  [L306:13]  —  等待认证失败事件或离线附件 later.bin 到达
    ├── test_groups.py  —  检查签名群状态的创建、加人和版本连续性  (8 处函数)
    │   ├── _genesis()  [L16]  —  生成群组测试使用的初始成员和签名状态
    │   ├── test_genesis_state_self_consistent()  [L22]  —  验证新建群的状态字段与签名互相一致
    │   ├── test_genesis_signature_binds_members()  [L32]  —  检查初始签名绑定实际成员列表
    │   ├── test_add_links_epoch_and_prev_hash()  [L49]  —  检查新增成员后版本递增且引用正确的上一摘要
    │   ├── test_add_by_non_member_rejected()  [L61]  —  确认非成员不能签署可接受的成员增加操作
    │   ├── test_epoch_gap_rejected()  [L70]  —  检查缺少中间版本的状态变更被拒绝
    │   ├── test_prev_hash_tamper_rejected()  [L87]  —  验证不匹配的上一状态摘要无法通过检查
    │   └── test_member_removal_rejected()  [L104]  —  确认当前只支持增加成员的流程拒绝删除成员
    ├── test_gui.py  —  回归桌面输入、联系人、消息列表与媒体交互  (25 处函数)
    │   ├── class FakeWorker  [L16]  —  模拟后台线程，记录界面提交的业务命令
    │   │   ├── __init__()  [L29]  —  初始化界面测试中的模拟工作线程和命令记录
    │   │   ├── submit()  [L33]  —  记录界面提交的命令与参数供断言
    │   │   ├── push_call_audio()  [L36]  —  模拟向后台提交麦克风帧的接口
    │   │   ├── stop_async()  [L39]  —  模拟后台线程发起异步停止
    │   │   └── wait()  [L42]  —  模拟等待线程结束并返回结果
    │   ├── app()  [L46]  —  构造或复用离屏 Qt 应用实例
    │   ├── snapshot()  [L50]  —  生成带示例好友、会话和资料的界面快照
    │   ├── test_login_and_modern_chat_window()  [L82]  —  检查登录窗口与聊天主窗口的主要交互入口
    │   ├── test_composer_enter_shift_and_ime()  [L134]  —  检查回车、组合键与输入法预编辑的输入行为
    │   │   ├── λ@144:32  [L144:32]  —  统计输入框发出的发送信号
    │   │   └── λ@163:37  [L163:37]  —  记录输入法组合输入期间是否误发发送信号
    │   ├── test_composer_grows_then_caps_at_six_lines()  [L191]  —  确认多行输入时自动增高并在第六行封顶
    │   ├── test_message_groups_only_show_avatar_on_the_first()  [L217]  —  确认连续同一发言者的首条消息才显示头像
    │   ├── test_incoming_friend_request_can_be_accepted()  [L258]  —  从界面接受一条收到的好友申请并核对命令
    │   ├── test_stage_send_and_paint_file_bubble()  [L306]  —  检查附件暂存、确认发送及文件气泡绘制
    │   ├── test_people_picker_cancel_and_finish()  [L396]  —  检查人员选择器的取消与完成两条路径
    │   ├── test_contacts_sections_partial_search_and_preview()  [L432]  —  核对通讯录分节、部分关键词查找及预览
    │   ├── test_large_video_preview_and_receive_progress()  [L512]  —  验证大视频的预览状态与接收进度显示
    │   ├── test_encrypted_video_requests_cache_playback()  [L591]  —  检查打开加密视频时请求缓存播放并在失败后复原
    │   ├── _jpeg_b64()  [L646]  —  生成用来测试图片展示的 JPEG Base64 样本
    │   ├── test_moment_cards_stay_in_a_centered_column()  [L660]  —  检查朋友圈动态列在不同窗口宽度下居中
    │   ├── test_empty_group_invite_and_group_search()  [L704]  —  验证空成员建群、后续邀请和群组查找入口
    │   ├── test_pending_group_does_not_unlock_chat()  [L780]  —  检查等待时不能发送消息、拒绝后关闭入口和群主审批按钮
    │   ├── test_voice_message_bubble_and_hold_to_send()  [L808]  —  检查语音气泡和长按录制后发送的界面操作
    │   └── test_voice_call_overlay_answers_and_hangs_up()  [L891]  —  检查通话浮层的接听与挂断命令
    ├── test_hybrid_ratchet.py  —  验证混合棘轮的换链、降级拒绝和旧状态迁移  (8 处函数)
    │   ├── _hybrid_bootstrap()  [L23]  —  初始化带后量子材料的双端棘轮测试会话
    │   ├── test_hybrid_roundtrip_both_directions()  [L58]  —  核对混合链双方来回通信均可解密
    │   ├── test_missing_pq_on_new_chain_rejected()  [L73]  —  确认新混合链缺少后量子封装时拒绝处理
    │   ├── test_tampered_pq_ct_fails_cleanly()  [L86]  —  确认后量子封装内容不符时安全失败
    │   ├── test_legacy_session_migrates_to_hybrid_on_reply()  [L99]  —  验证符合升级条件的旧会话在回复时转入混合链
    │   ├── test_pq_state_survives_store_roundtrip()  [L128]  —  检查后量子状态在本机保存和重新读取后保持一致
    │   └── test_engine_upgrades_legacy_session_before_send()  [L147]  —  检查引擎发送前能按条件补齐旧会话的后量子材料
    │       └── fake_request()  [L176]  —  为旧会话升级测试返回预先准备的请求应答
    ├── test_local_messages.py  —  验证本机消息与重试文本密封保存、重开后搜索及元数据校验  (1 处函数)
    │   └── test_message_and_retry_text_are_sealed_and_searchable_after_reopen()  [L8]  —  检查本机消息和重试文本加密存储，并在重新打开账号后可正常检索
    ├── test_logic.py  —  检查输入规则及消息的分组逻辑  (5 处函数)
    │   ├── test_enter_action_respects_shift_and_composition()  [L17]  —  覆盖回车发送、Shift 换行和输入法组合输入的判断
    │   ├── test_composer_height_caps_at_six_lines()  [L26]  —  检查消息编辑器高度最多容纳六行
    │   ├── test_consecutive_messages_share_one_avatar()  [L35]  —  确认同一人连续发言时共用一个头像
    │   ├── test_thousand_messages_still_group()  [L51]  —  检查千条消息下仍能正确划分连续发言
    │   └── test_day_reply_and_security_copy()  [L63]  —  核对日期分隔、引用回复以及加密提示文案
    ├── test_native_app.py  —  在本地 TLS 服务上驱动真实桌面工作线程和窗口  (33 处函数)
    │   ├── test_service()  [L23]  —  创建供原生桌面界面测试连接的临时中继服务
    │   │   ├── serve()  [L30]  —  在独立事件循环里运行测试监听服务
    │   │   └── λ@37:38  [L37:38]  —  在线程中启动异步测试服务
    │   ├── wait_for()  [L47]  —  轮询 Qt 事件，等待待测界面达到指定状态
    │   ├── desktop()  [L58]  —  准备临时桌面配置、控制器和账号环境
    │   ├── close_options()  [L74]  —  定位窗口关闭时提供的操作选项
    │   ├── register()  [L84]  —  从测试登录界面完成账号注册
    │   ├── test_cancel_close_preserves_login_form_and_only_one_prompt()  [L93]  —  验证取消关闭会保留登录表单并且只出现一个确认框
    │   ├── test_escape_in_login_does_not_bypass_choices_and_exit_is_explicit()  [L112]  —  确认 Esc 不会绕过关闭选择，只有明确退出才结束应用
    │   ├── test_close_chat_minimize_and_cancel_keep_draft_and_session()  [L126]  —  检查最小化及取消关闭后会话和草稿仍然存在
    │   │   ├── λ@128:27  [L128:27]  —  等待关闭确认测试的主窗口出现
    │   │   └── λ@146:27  [L146:27]  —  确认退出后工作线程已停止
    │   ├── test_receive_messages_during_close_dialog_and_while_minimized()  [L150]  —  验证关闭确认框可见和窗口最小化时仍能收件
    │   │   ├── λ@152:27  [L152:27]  —  等待接收消息测试的主窗口出现
    │   │   ├── until()  [L157]  —  等待指定来件或窗口条件成立
    │   │   └── exercise()  [L163]  —  在另一端发消息并分别检查两个窗口状态下的收件
    │   │       ├── λ@170:25  [L170:25]  —  等待对方好友列表出现 laptop
    │   │       ├── λ@174:25  [L174:25]  —  确认关闭确认框显示时仍收到消息
    │   │       └── λ@177:25  [L177:25]  —  确认窗口最小化后仍收到消息
    │   ├── test_login_completing_during_close_choice_preserves_user_intent()  [L186]  —  覆盖登录完成与关闭选择并发时用户意图的保留
    │   │   └── λ@191:27  [L191:27]  —  等待登录与关闭选择并发时出现主窗口
    │   ├── test_reconnect_after_long_network_loss_and_reject_an_untrusted_service()  [L200]  —  核验长时间断网后重连以及对不受信服务的处理
    │   │   ├── delay()  [L212]  —  缩短或控制重试等待，使测试按预期时序执行
    │   │   ├── flaky()  [L215]  —  模拟多次网络故障再恢复连接
    │   │   ├── untrusted()  [L220]  —  模拟服务身份不符合已固定配置的情况
    │   │   └── exercise()  [L223]  —  驱动网络故障、重连和不可信服务的完整测试步骤
    │   └── test_window_login_restart_and_profile_lock()  [L235]  —  验证界面登录、重新启动和同一配置的单实例锁
    │       ├── start()  [L239]  —  启动一个隔离的应用控制器
    │       ├── attempt()  [L245]  —  尝试获取同一配置的应用锁或再次进入登录流程
    │       ├── stop()  [L252]  —  停止测试应用并释放所用资源
    │       ├── λ@262:23  [L262:23]  —  等待首次登录成功或按钮恢复可用
    │       ├── λ@279:23  [L279:23]  —  等待重开窗口的连接按钮可用
    │       └── λ@283:23  [L283:23]  —  等待重开后的登录得到结果
    ├── test_native_gui.py  —  覆盖注册、解锁和添加账号的 Qt 表单  (8 处函数)
    │   ├── test_native_login_has_no_web_entry_or_prefilled_credentials()  [L15]  —  检查登录界面没有网页端入口且没有预填凭据
    │   ├── test_disconnected_installer_requires_trusted_profile()  [L76]  —  确认通用安装包首次启动必须取得受信任的连接配置
    │   ├── test_desktop_and_narrow_layout()  [L86]  —  检查标准桌面宽度与窄窗口两种布局
    │   ├── test_science_building_fits_login_and_keeps_both_towers_in_view()  [L130]  —  检查登录背景取景能同时保留理科大楼两座楼体
    │   ├── test_login_still_works_without_the_campus_image()  [L160]  —  确认校园插图缺失时仍可使用登录控件
    │   ├── test_private_thread_hides_previews_and_checks_the_right_identity()  [L172]  —  检查私密分会话隐藏摘要且核对的是实际对端身份
    │   ├── test_switching_recipients_does_not_move_drafts_or_attachments()  [L201]  —  确认切换收件人时不会把草稿或待发附件带给其他人
    │   └── test_resizing_reflows_message_height_before_paint()  [L232]  —  验证消息宽度改变后在绘制前已重新计算行高
    ├── test_native_service.py  —  验证 TLS 服务、连接资料、设备密钥持久化和来源限制  (6 处函数)
    │   ├── test_native_tls_accepts_only_the_expected_server()  [L14]  —  核对原生 TLS 连接仅接受预先配置的服务身份
    │   ├── exercise_tls()  [L18]  —  创建临时 TLS 服务并执行受信与不受信两种连接
    │   ├── test_credentials_survive_restart_and_bad_credentials_never_regenerate()  [L53]  —  验证重启后密钥仍可读取，损坏凭据不会触发静默重建
    │   │   └── class Store  [L58]  —  在测试中模拟操作系统的凭据存储
    │   │       ├── get_password()  [L61]  —  从测试替身读取保存的凭据
    │   │       └── set_password()  [L64]  —  在内存凭据替身中写入指定账号值
    │   └── test_reject_incomplete_or_redirected_profile()  [L94]  —  检查不完整或被改到其他目的地的服务配置遭拒
    ├── test_pio.py  —  检查定位读写的兼容实现、短写与游标保护  (3 处函数)
    │   └── test_positioned_io_without_native_calls()  [L9]  —  在缺少原生定位接口的环境里验证偏移读写
    │       ├── λ@14:38  [L14:38]  —  模拟每次最多只写五个字节的系统调用
    │       └── transfer()  [L20]  —  并发执行指定区间的数据传输并检查内容
    ├── test_pq_opk.py  —  检查一次性后量子预密钥的发放、验证、消耗和补充  (9 处函数)
    │   ├── test_identity_roundtrip_keeps_pq_opks()  [L30]  —  检查身份材料保存再加载后仍包含一次性后量子密钥
    │   ├── test_fetch_bundle_pops_pq_opk_only_when_asked()  [L45]  —  检查只有明确请求才会取走一次性后量子预密钥
    │   ├── test_register_payload_stays_under_frame_limit()  [L75]  —  核对注册报文在约定的最大帧范围内
    │   ├── test_server_rejects_bad_pq_opk_signature()  [L98]  —  验证中继拒绝签名不合法的一次性后量子预密钥
    │   ├── test_old_vault_refills_pq_opks()  [L112]  —  验证旧版保险库可以补齐一次性后量子密钥
    │   │   └── fake_request()  [L123]  —  模拟中继对补充公钥请求的应答
    │   ├── test_classic_handshake_refused_when_pq_present()  [L137]  —  检查已有后量子材料的收端拒绝缺少混合材料的经典握手
    │   └── test_upgrade_fetch_does_not_ask_to_consume_pq_opk()  [L171]  —  检查旧会话升级时仅取所需的长期公钥
    │       └── fake_request()  [L185]  —  记录升级时发出的取包参数并返回测试公钥包
    ├── test_pqxdh.py  —  检查混合握手两端的一致性与传统会话路径  (8 处函数)
    │   ├── _hybrid_sk_pair()  [L19]  —  构造混合握手双方并分别计算共享秘密
    │   ├── test_hybrid_sk_equal_with_opk()  [L42]  —  检查带经典一次性预密钥时混合握手结果一致
    │   ├── test_hybrid_sk_equal_without_opk()  [L48]  —  检查没有经典一次性预密钥时混合握手结果仍一致
    │   ├── test_hybrid_sk_differs_from_classic()  [L53]  —  确认混合与经典派生路径在相同场景使用不同材料
    │   ├── test_initial_signature_binds_pq_ct_and_pq_pub()  [L70]  —  检查初始签名覆盖后量子封装密文和所用公钥
    │   ├── test_one_time_pq_matches_and_long_term_key_does_not()  [L118]  —  验证一次性预密钥的配对结果与长期密钥情形有别
    │   ├── test_encapsulation_key_is_bound_into_hkdf_and_signature()  [L159]  —  检查封装公钥同时参与密钥派生和首包签名绑定
    │   └── test_classic_path_still_works()  [L207]  —  验证双方只支持经典方式时仍可正常协商
    ├── test_privacy.py  —  验证私密等级、多条会话和本机媒体缓存  (15 处函数)
    │   ├── _sealed_record()  [L22]  —  为隐私用例生成本机加密的媒体记录
    │   ├── test_history_body_with_blob_id_is_unsaved()  [L34]  —  核验只有远端附件标识时历史不会误显为已另存
    │   ├── test_conversation_privacy_store_roundtrip()  [L52]  —  检查隐私等级写入、重新打开及恢复
    │   ├── test_media_save_allowed_logic()  [L63]  —  覆盖普通与高隐私级别下不同媒体类型的另存规则
    │   ├── _finish()  [L82]  —  模拟一个入站媒体任务的下载完成过程
    │   │   ├── fake_download_to_cache()  [L83]  —  用预备好的缓存替代真实的网络分片下载
    │   │   └── fake_request()  [L91]  —  模拟中继完成回执以便检查本机状态
    │   ├── test_media_not_saved_by_default_and_save_writes_plaintext()  [L100]  —  确认收到媒体不自动另存，用户明确保存时能导出明文
    │   ├── test_high_privacy_cannot_save()  [L132]  —  确认私密会话中受限媒体不能另存为明文
    │   ├── test_new_file_job_avoids_sqlite_in_worker_thread()  [L152]  —  检查创建附件任务时后台文件线程不会直接操作 SQLite 连接
    │   │   └── run()  [L167]  —  在异步环境中实际执行新建文件任务的测试步骤
    │   ├── test_thread_is_announced_and_keeps_its_privacy()  [L188]  —  核对新分会话会通知对端且保留自己的隐私等级
    │   └── _thread()  [L192]  —  建立双方分会话并检查通知、存储和等级恢复
    │       ├── λ@206:30  [L206:30]  —  筛选标志新会话开始的消息
    │       └── λ@211:36  [L211:36]  —  确认收到仅属于该聊天的正文
    ├── test_security_regressions.py  —  验证固定身份、异常网络字段与可靠离线队列  (4 处函数)
    │   ├── test_pinned_identity_cannot_be_silently_replaced()  [L14]  —  验证已固定的对端身份不能无提示被替换
    │   │   └── fake_request()  [L29]  —  模拟返回与原身份不符的公开资料
    │   ├── test_malformed_ratchet_payload_rejected()  [L61]  —  确认结构错误的棘轮载荷在解码时被拒收
    │   └── test_offline_queue_can_delete_only_delivered_prefix()  [L74]  —  检查离线推送中断时只删除已成功交付的队首记录
    ├── test_session_recovery.py  —  结合真实本机库验证丢包、重试、乱序和会话恢复  (20 处函数)
    │   ├── class Link  [L15]  —  在可控传输条件下连接两个真实本机引擎
    │   │   ├── __init__()  [L16]  —  为会话恢复场景准备两端账号、存储和模拟链路
    │   │   ├── reopen()  [L22]  —  从同一份本机数据库重启用户引擎
    │   │   ├── close()  [L36]  —  关闭模拟链路及两端的本机资源
    │   │   ├── request()  [L40]  —  模拟中继收发、取公钥与应答操作
    │   │   ├── send()  [L54]  —  运行一端发送并保留其实际信封
    │   │   └── receive()  [L59]  —  把选定的信封交给收件侧处理
    │   ├── link()  [L68]  —  构造供测试使用的完整双端通信环境
    │   ├── test_full_envelopes_and_late_messages_across_restarts()  [L76]  —  验证全封装信封在多次重启后仍能接收迟到消息
    │   │   └── scenario()  [L77]  —  按乱序交付、双向换链和重新打开的次序核对补收与重复拒绝
    │   ├── test_failure_to_store_session_does_not_consume_prekeys()  [L104]  —  检查会话写入失败时不会耗用一次性预密钥
    │   │   └── scenario()  [L105]  —  模拟持久化异常，比较前后预密钥状态并再次处理有效信封
    │   ├── test_rejected_metadata_and_wrong_peer_leave_valid_message_usable()  [L124]  —  验证元数据或发送者不符的输入不会破坏随后合法消息的解密
    │   │   └── scenario()  [L125]  —  依次送入不符的元数据、错误对端和合法原件，比较会话结果
    │   ├── test_failed_outbox_transaction_never_advances_a_chain()  [L142]  —  检查发件箱事务写入失败不会提前推进发送链
    │   │   └── scenario()  [L143]  —  模拟 SQLite 写入失败并核对内存、磁盘和网络发送记录
    │   ├── test_outbox_after_restart_retries_exact_frame()  [L162]  —  验证重启后按原始密文帧重发，避免二次推链
    │   │   └── scenario()  [L163]  —  模拟确认丢失、重启与清队列并核对实际发出的信封
    │   │       └── timeout()  [L164]  —  在请求阶段模拟中继确认超时
    │   └── test_hybrid_state_requires_full_encapsulation()  [L185]  —  核验已有混合状态收到缺少完整封装的信封时拒绝处理
    │       └── scenario()  [L188]  —  比较缺少封装与完整信封下的会话状态与解密结果
    ├── test_social.py  —  覆盖好友申请、隐私、群同意流程和动态互动  (27 处函数)
    │   ├── engine()  [L22]  —  为社交集成场景创建可连接的用户引擎
    │   ├── wait_until()  [L26]  —  等待异步社交事件满足断言条件
    │   ├── test_cleaners_reject_oversize_avatar_and_file()  [L36]  —  检查头像及文件内容的允许大小边界
    │   ├── test_social_friends_moments_privacy_and_files()  [L45]  —  启动好友、动态、可见性与文件的联动验证
    │   ├── _social()  [L49]  —  按多用户操作次序核验关系、动态权限与传输结果
    │   │   ├── λ@67:26  [L67:26]  —  检查 Bob 收到 Alice 的好友申请
    │   │   ├── λ@70:26  [L70:26]  —  检查 Alice 能看到 Bob 的拒绝记录
    │   │   ├── λ@75:26  [L75:26]  —  等待 Bob 收到 Alice 重新发起的申请
    │   │   ├── λ@77:26  [L77:26]  —  检查 Alice 与 Bob 的好友关系双向同步
    │   │   ├── λ@79:26  [L79:26]  —  在 Bob 的私聊记录中查找同意后发送的消息
    │   │   ├── λ@82:26  [L82:26]  —  确认 Bob 和 Carol 的好友关系已同步
    │   │   ├── λ@102:26  [L102:26]  —  检查 Dave 的好友列表已出现 Alice
    │   │   ├── λ@105:26  [L105:26]  —  确认 Bob 已看到 Alice 的新显示名
    │   │   ├── λ@121:13  [L121:13]  —  等待指定动态同时出现 Bob 的点赞和目标评论
    │   │   ├── λ@157:26  [L157:26]  —  验证隐身对好友和本人的显示不同
    │   │   ├── λ@166:26  [L166:26]  —  确认已删除的动态从 Alice 的列表消失
    │   │   └── λ@170:26  [L170:26]  —  在 Bob 的历史记录中查找 note.txt
    │   ├── test_group_consent_search_and_empty_group()  [L182]  —  验证空群创建、群搜索与同意后入群流程
    │   ├── _wait_member()  [L186]  —  等到指定账号出现在目标群成员表中
    │   │   └── λ@188:9  [L188:9]  —  确认所有参与端都看到了指定群成员
    │   ├── _group_consent()  [L193]  —  模拟邀请、拒绝与主动申请，检查各端的成员状态同步
    │   │   ├── λ@209:26  [L209:26]  —  确认群同意测试所需的双方好友关系
    │   │   ├── λ@212:26  [L212:26]  —  等待 Alice 的好友名单包含 Carol
    │   │   └── λ@248:13  [L248:13]  —  检查 Alice 的群申请列表中是否出现 Carol
    │   ├── test_member_invitation_needs_both_decisions()  [L267]  —  运行普通成员邀请好友时的双方确认用例
    │   ├── _member_invitation()  [L271]  —  覆盖任意确认顺序、拒绝重邀、过期提交和群主重启
    │   └── test_upgrade_does_not_treat_member_as_owner()  [L340]  —  核对旧审批数据迁移不会把普通成员的决定当成群主同意
    ├── test_store.py  —  验证使用本机口令解锁后恢复持久化会话  (2 处函数)
    │   ├── test_password_unlocks_ratchet_and_continues()  [L9]  —  检查输入正确口令后可恢复会话并继续加密收发
    │   └── test_session_and_outbox_commit_together()  [L39]  —  检查棘轮会话和待发信封必须在同一事务提交
    ├── test_ui.py  —  检查终端键盘操作、布局与安全提示  (10 处函数)
    │   ├── class MemStore  [L18]  —  为终端界面测试提供内存中的历史数据
    │   │   ├── __init__()  [L19]  —  建立终端界面测试用的内存历史数据
    │   │   ├── get_history()  [L29]  —  从模拟存储返回指定会话记录
    │   │   └── recent_messages()  [L32]  —  从模拟存储返回近期消息
    │   ├── _engine()  [L40]  —  为终端画面准备具有测试数据的聊天引擎
    │   ├── test_drain_keys_utf8_and_arrows()  [L55]  —  检查中文多字节按键与方向键序列的输入解析
    │   ├── test_edit_composer_and_chat_switch()  [L83]  —  核验文本编辑与当前会话切换操作
    │   ├── test_sidebar_orders_recent_chat_first()  [L96]  —  核对侧栏按最近会话优先的规则排序
    │   ├── test_render_shows_project_bubbles_and_security()  [L107]  —  检查应用名、聊天气泡和安全信息可被渲染
    │   ├── test_narrow_layout_hides_sidebar_but_keeps_chat()  [L125]  —  确认窄终端隐藏侧栏后仍保留聊天区域
    │   └── test_tty_boots_project_name()  [L139]  —  用伪终端检查程序启动时能显示项目名称
    ├── test_voice.py  —  检查语音波形、语音附件和密文缓存  (7 处函数)
    │   ├── _pcm()  [L35]  —  生成已知采样长度的 PCM 测试音频
    │   ├── test_wav_duration_and_cancel_gesture()  [L41]  —  检查 WAV 转换、时长换算和上滑取消手势
    │   ├── test_voice_history_has_no_key()  [L61]  —  确认语音历史不含附件解密密钥
    │   ├── test_plain_wav_attachment_is_not_a_voice_message()  [L92]  —  验证普通 WAV 附件不会自动变成语音留言
    │   ├── test_voice_is_sealed_and_delivered()  [L126]  —  核对语音内容加密后能在对端还原、展示和播放
    │   └── _deliver()  [L130]  —  启动语音收发双方并检查实际传输及历史记录
    │       └── λ@152:13  [L152:13]  —  筛选附件元数据中标为语音的文件消息
    └── test_x3dh.py  —  验证有无一次性预密钥时传统握手的双方结果  (6 处函数)
        ├── _sk_pair()  [L19]  —  生成经典握手的两端协商结果供断言
        ├── test_both_sides_sk_equal_with_opk()  [L34]  —  检查存在一次性预密钥时双方派生值一致
        ├── test_both_sides_sk_equal_without_opk()  [L40]  —  检查缺少一次性预密钥时双方仍能协商一致
        ├── test_with_and_without_opk_produce_different_sk()  [L46]  —  对比是否使用一次性预密钥这两种路径的结果
        ├── test_spk_signature_binds_username()  [L57]  —  确认签名预密钥的认证输入绑定账号名称
        └── test_initial_message_signature()  [L67]  —  检查首包签名对握手材料的约束与验证
~~~
