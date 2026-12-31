# 大黄蜂 ESP32-S3 · OpenAI Live 语音音箱

**中文** | [English](README_en.md) | [日本語](README_ja.md)

`openai` 分支面向 [MZ33-JJYX-S3-7014](firmware/doit/MZ33-JJYX-S3-7014)。设备通过 Wi-Fi 直连 OpenAI Live，支持 WebRTC 和 WebSocket 双向语音对话。主页底部实时显示你说的话和助手的回答，无需自建中转服务器。

![大黄蜂智能音箱，7014 负责语音前端，ESP32-S3 负责联网和触屏交互](docs/intro.png)

## 首次构建与烧录

**每次运行 `idf.py` 都请带上 [`live.cfg`](firmware/doit/MZ33-JJYX-S3-7014/live.cfg)**。`build.cfg` 仍用于小智固件。Live 版本跳过小智激活、启动时的 OTA 检查和 MCP 工具注册。蓝牙和 TF 卡音乐可通过按键控制。

### 1. 准备依赖

安装 Git，激活 ESP-IDF 5.5.4 环境，准备可访问下表所列模型的 API 项目密钥。在仓库根目录执行以下命令。两种协议都需要运行准备脚本，它会把指定版本的 SDK 和依赖下载到 `.live/`。

```bash
python scripts/prepare_live.py
idf.py @firmware/doit/MZ33-JJYX-S3-7014/live.cfg menuconfig
```

### 2. 配置直连

在 **Xiaozhi Assistant** 菜单中设置以下三项，保存并退出。

| 选项 | 填写方式 |
| --- | --- |
| OpenAI Live Transport | 默认选 WebRTC。网络限制 UDP 时可试 WebSocket (WSS) |
| OpenAI Base URL | 默认 `https://api.openai.com/v1`。自定义网关也要填写含版本路径的 HTTPS 地址 |
| OpenAI API Key | 只填密钥，不加 `Bearer ` 前缀或空格 |

**仅限个人开发测试。** 设备会把密钥发给配置的服务。只使用可信地址及该服务签发的密钥。密钥以明文保存在 `sdkconfig.live`，可能留在 `sdkconfig.live.old`，也会编入固件。请勿分享这些配置、`build-live/`、固件或 Flash 备份。

### 屏幕语言

在 **Xiaozhi Assistant → Default Language** 选择 **English**（`CONFIG_LANGUAGE_EN_US=y`）或 **Chinese**（`CONFIG_LANGUAGE_ZH_CN=y`），保存后重新编译、烧录。这个选项控制设备界面和本地提示，实时字幕跟随服务返回的原文。

每种语言的文案集中在 `main/assets/locales/<语言代码>/language.json` 的 `strings` 中。为菜单里已有的语言补充翻译时，参照[英文](main/assets/locales/en-US/language.json)和[中文](main/assets/locales/zh-CN/language.json)填写同名键，保留 `%d`、`%u` 等占位符及顺序。缺失键回退到英文。构建会为 C 页面和 C++ 应用生成同一份语言头，无需修改页面代码。新文字系统需确认字体覆盖相应字符。

### 3. 编译、烧录并查看串口

用 USB 数据线连接音箱，在仓库根目录执行以下命令。按 `Ctrl+]` 退出串口监视器。

```bash
idf.py @firmware/doit/MZ33-JJYX-S3-7014/live.cfg build flash monitor
```

只编译时执行以下命令。

```bash
idf.py @firmware/doit/MZ33-JJYX-S3-7014/live.cfg build
```

### 4. 开始对话

1. 首次配网时，用手机连接屏幕提示的 Wi-Fi 热点，按提示打开配网页，选择家庭 Wi-Fi 并输入密码。
2. 回到主页，单击电源键或说唤醒词。等屏幕显示 **Live** 后再说话。
3. 底部字幕栏显示最新发言者的文字，长句滚动显示。双方同时说话时，字幕会切换到最近收到的发言片段。
4. 再次单击电源键结束会话。**会话期间麦克风持续上传音频，可能产生 API 费用。**

## 连接方式与语音设置

两种协议共用 Base URL。以 `https://voice.example.com/v1` 为例，固件会自动补上 `/live/sessions`，请勿手动追加。

| 协议 | 实际连接 | 网络要求 |
| --- | --- | --- |
| [WebRTC](https://github.com/openai/openai-live-esp32) | `POST https://voice.example.com/v1/live/sessions` | HTTPS 建立会话，音频通过 WebRTC 传输，需放行 UDP |
| [WebSocket](https://developers.openai.com/api/docs/guides/voice-websockets?api=live) | `wss://voice.example.com/v1/live/sessions` | 事件和双向音频共用一条 TLS 连接，网关须支持 Live 协议 |

| 固件设置 | 当前值 |
| --- | --- |
| 语音模型 | `gpt-live-1.2` |
| 委派问题时使用的 Responses 模型 | `gpt-6-luna` |
| 音色 | `marin` |
| 角色指令 | 使用用户的语言简短回答，必要时委派问题 |

协议、地址和密钥可通过 `menuconfig` 修改，保存后重新编译并烧录。模型、音色和角色指令目前写在代码中。WebRTC 使用 [SDK](https://github.com/openai/openai-live-esp32) 的语音模型和音色，[会话初始化](main/protocols/openai_live.cc) 设置角色和委派模型。WebSocket 在 [`kLiveStart`](main/protocols/live_ws_events.h) 中定义这些参数。

## 配置文件与故障排查

[`live.cfg`](firmware/doit/MZ33-JJYX-S3-7014/live.cfg) 将配置保存在根目录的 `sdkconfig.live`，产物为 `build-live/xiaozhi.bin` 和 `build-live/doit_assets.bin`。缺少 `sdkconfig.live` 时，ESP-IDF 会根据项目、芯片、主板和 [Live 默认配置](firmware/doit/MZ33-JJYX-S3-7014/sdkconfig.defaults.live) 重新生成，已有配置优先。恢复默认值前请备份并移走 `sdkconfig.live`，再运行上面的 `menuconfig` 重新填写密钥。

| 现象 | 检查方法 |
| --- | --- |
| 找不到 `sdkconfig` 或看不到 Live 菜单 | 确认命令使用 `@firmware/doit/MZ33-JJYX-S3-7014/live.cfg`，检查 `sdkconfig.live` |
| 缺少 Live 组件 | 激活 ESP-IDF 环境后重新运行 `python scripts/prepare_live.py` |
| 一直显示连接中 | 检查 Wi-Fi、密钥、模型权限和 Base URL。WebRTC 信令成功后仍无法通话时，检查 UDP 或切换 WSS |
| WebSocket 升级失败 | 确认网关支持 Live 的 WebSocket 升级。仅支持 Realtime API 的网关无法使用此模式 |
| 有语音但无字幕 | 回到主页，确认服务返回 `session.input_transcript.delta` 和 `session.output_transcript.delta`。详见[音频与字幕链路](main/audio/README.md) |

## 常用操作

| 操作 | 在主页 | 在音乐页 |
| --- | --- | --- |
| 单击电源键 | 开始或结束对话，音量条显示时先收起音量条 | 播放或暂停 |
| 单击模式键 | 进入音乐页 | 暂停播放并返回主页 |
| 双击模式键 | — | 在蓝牙和 TF 卡之间切换 |
| 单击音量 + / − | 调高或调低音量 | 调高或调低音量 |
| 长按音量 + / − | — | 上一首 / 下一首 |

## 硬件与固件

| 模块 | 板级配置 |
| --- | --- |
| 主控与存储 | ESP32-S3，16 MB Flash，启用 PSRAM |
| 显示与触控 | 360 × 360 LCD，JD9855 显示驱动，CST816D 触控 |
| 音频 | 7014 通过 UART 与主控通信，VB 驱动按 16 kHz 处理音频，Live SDK 使用 24 kHz 单声道 PCM |
| 资源分区 | [分区表](firmware/doit/MZ33-JJYX-S3-7014/16m_mz33.csv) 为 `doit_assets` 预留 10 MiB |

开发时可从 [引脚定义](firmware/doit/MZ33-JJYX-S3-7014/config.h)、[板级配置](firmware/doit/MZ33-JJYX-S3-7014/sdkconfig.defaults.board) 和 [主板初始化与按键逻辑](firmware/doit/MZ33-JJYX-S3-7014/mz33_s3_701.cc) 入手。构建时，系统会将[随项目提供的资源](firmware/doit/MZ33-JJYX-S3-7014/assets/SYS) 打包为 `doit_assets.bin`。

## 项目来源

固件基于 [小智 ESP32](https://github.com/78/xiaozhi-esp32) 和 [OpenAI Live ESP32 SDK](https://github.com/openai/openai-live-esp32)。项目采用 [MIT 许可证](LICENSE)。

## 联系我们

技术交流、硬件定制或商业合作：

- Email: [lihonggang@doit.am](mailto:lihonggang@doit.am)
- 产品购买链接：
  1. [https://www.doiting.com/product/ai-speaker](https://www.doiting.com/product/ai-speaker)
  2. [https://item.taobao.com/item.htm?abbucket=0&id=1106259343032](https://item.taobao.com/item.htm?abbucket=0&id=1106259343032)

微信：

![微信联系方式](docs/wechat_qrcode.jpg)

欢迎交流 ESP32、AI 硬件和嵌入式系统开发。
