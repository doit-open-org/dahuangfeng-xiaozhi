# 大黄蜂 ESP32-S3 智能音箱

**中文** | [English](README_en.md) | [日本語](README_ja.md)

大黄蜂是一款基于 [小智 ESP32](https://github.com/78/xiaozhi-esp32) 的触屏 AI 音箱，使用 [MZ33-JJYX-S3-7014](firmware/doit/MZ33-JJYX-S3-7014) 主板。7014 负责语音输入和唤醒词检测，ESP32-S3 负责 Wi-Fi 连接和触屏交互。连接 Wi-Fi 后，可以唤醒音箱进行语音对话，屏幕会随聆听、思考等状态显示动态表情。

## 分支与语音协议导览

先按目标服务选择分支，再按网络条件选择协议。使用小智服务或通过 MCP 控制音乐，留在当前 `main` 分支。要用 API Key 直连 OpenAI Live，请切换到 [`openai` 分支](https://github.com/doit-open-org/dahuangfeng-xiaozhi/blob/openai/README.md)。

| 服务与分支 | 语音协议 | 传输方式 | 构建入口 |
| --- | --- | --- | --- |
| 小智 · `main` | [MQTT + UDP](docs/mqtt-udp.md) | MQTT 传控制消息，UDP 传双向音频 | [`build.cfg`](firmware/doit/MZ33-JJYX-S3-7014/build.cfg) |
| 小智 · `main` | [WebSocket](docs/websocket.md) | 同一连接传 JSON 控制消息和二进制音频 | `build.cfg` |
| OpenAI Live · `openai` | WebRTC（默认） | HTTPS 建立会话，音频走 WebRTC，需放行 UDP | [`live.cfg` 配置指南](https://github.com/doit-open-org/dahuangfeng-xiaozhi/blob/openai/README.md) |
| OpenAI Live · `openai` | WebSocket (WSS) | 事件与音频共用一条 TLS 连接，适合 UDP 受限的网络 | `live.cfg` |

两个分支的 WebSocket 消息格式不同。直连 OpenAI 需要切换分支并重新烧录，仅修改小智的 WebSocket 地址无法切换服务。[MCP](docs/mcp-usage.md) 用于调用设备工具，音频仍由所选语音协议传输。

[构建固件](#构建固件) · [常用操作](#常用操作) · [硬件与固件](#硬件与固件) · [联系我们](#联系我们)

![大黄蜂智能音箱，7014 负责语音前端，ESP32-S3 负责联网和触屏交互](docs/intro.png)

听音乐时，可以通过蓝牙播放手机里的歌曲，也可以直接播放 TF 卡里的音乐。固件通过 MCP 提供音源切换、曲目查询和切歌功能。接入支持这些工具的 AI 服务后，可以试着说“切换到 TF 卡模式”或“播放下一首”。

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
| 音频 | 7014 通过 UART 连接主控，[VB 驱动](main/audio/codecs/vb_audio_codec.cc) 的输入和输出采样率均为 16 kHz |
| 资源分区 | [分区表](firmware/doit/MZ33-JJYX-S3-7014/16m_mz33.csv) 为 `doit_assets` 预留 10 MiB |

开发时可从 [引脚定义](firmware/doit/MZ33-JJYX-S3-7014/config.h)、[板级配置](firmware/doit/MZ33-JJYX-S3-7014/sdkconfig.defaults.board) 和 [主板初始化与按键逻辑](firmware/doit/MZ33-JJYX-S3-7014/mz33_s3_701.cc) 入手。构建时，系统会将[随项目提供的资源](firmware/doit/MZ33-JJYX-S3-7014/assets/SYS) 打包为 `doit_assets.bin`。

## 构建固件

激活 ESP-IDF 5.5.4 环境后，在项目根目录执行以下命令：

```bash
idf.py @firmware/doit/MZ33-JJYX-S3-7014/build.cfg build
```

### 选择小智协议

默认情况下，[固件](main/application.cc) 根据 OTA 服务下发的配置选择协议。两种配置同时存在时优先 MQTT + UDP，仅有 WebSocket 配置时使用 WebSocket。两者都缺失时会尝试 MQTT，连接仍需有效的服务配置。

如需固定连接到兼容小智协议的 WebSocket 服务器，请执行以下命令。

```bash
idf.py @firmware/doit/MZ33-JJYX-S3-7014/build.cfg menuconfig
```

在 **Xiaozhi Assistant** 中启用 **Force Fixed Websocket**，填写 **Websocket URL** 和 **Websocket Access Token**。保存后用 USB 数据线连接设备，执行以下命令编译、烧录并查看串口日志。

```bash
idf.py @firmware/doit/MZ33-JJYX-S3-7014/build.cfg build flash monitor
```

### 配置与构建产物

如果根目录缺少 `sdkconfig`，ESP-IDF 会依次加载项目、ESP32-S3 和 MZ33 的默认配置，自动生成 `sdkconfig` 并编译固件。已有的 `sdkconfig` 优先于默认配置。若要恢复板级默认值，请先将现有 `sdkconfig` 改名备份，再执行上述命令。

已在没有 `sdkconfig` 和 `build/` 的环境中完成构建，生成的 `sdkconfig` 与仓库版本逐字节一致。构建产物包括 `build/xiaozhi.bin` 和 `build/doit_assets.bin`，尚未验证实机运行。

## 联系我们

技术交流、硬件定制或商业合作：

- Email: [lihonggang@doit.am](mailto:lihonggang@doit.am)
- 产品购买链接：
  1. [https://www.doiting.com/product/ai-speaker](https://www.doiting.com/product/ai-speaker)
  2. [https://item.taobao.com/item.htm?abbucket=0&id=1106259343032](https://item.taobao.com/item.htm?abbucket=0&id=1106259343032)

微信：

![微信联系方式](docs/wechat_qrcode.jpg)

欢迎交流 ESP32、AI 硬件和嵌入式系统开发。

## 小智 ESP32 上游资料

以下资料介绍上游项目的通用功能和其他开发板。大黄蜂的硬件选型和固件配置以本页上方的说明为准。

<details>
<summary>展开上游项目介绍、硬件清单和开发文档</summary>

## 视频

👉 [人类：给 AI 装摄像头 vs AI：当场发现主人三天没洗头【bilibili】](https://www.bilibili.com/video/BV1bpjgzKEhd/)

👉 [手工打造你的 AI 女友，新手入门教程【bilibili】](https://www.bilibili.com/video/BV1XnmFYLEJN/)

## 介绍

这是一个由虾哥开源的 ESP32 项目，以 MIT 许可证发布，允许任何人免费使用，或用于商业用途。

我们希望通过这个项目，能够帮助大家了解 AI 硬件开发，将当下飞速发展的大语言模型应用到实际的硬件设备中。

如果你有任何想法或建议，请随时提出 Issues 或加入 QQ 群：1011329060

### 基于 MCP 控制万物

小智 AI 聊天机器人作为一个语音交互入口，利用 Qwen / DeepSeek 等大模型的 AI 能力，通过 MCP 协议实现多端控制。

![通过MCP控制万物](docs/mcp-based-graph.jpg)

### 已实现功能

- Wi-Fi / ML307 Cat.1 4G
- 离线语音唤醒 [ESP-SR](https://github.com/espressif/esp-sr)
- 支持两种通信协议（[Websocket](docs/websocket.md) 或 MQTT+UDP）
- 采用 OPUS 音频编解码
- 基于流式 ASR + LLM + TTS 架构的语音交互
- 声纹识别，识别当前说话人的身份 [3D Speaker](https://github.com/modelscope/3D-Speaker)
- OLED / LCD 显示屏，支持表情显示
- 电量显示与电源管理
- 支持多语言（中文、英文、日文）
- 支持 ESP32-C3、ESP32-S3、ESP32-P4 芯片平台
- 通过设备端 MCP 实现设备控制（音量、灯光、电机、GPIO 等）
- 通过云端 MCP 扩展大模型能力（智能家居控制、PC桌面操作、知识搜索、邮件收发等）

## 硬件

### 面包板手工制作实践

详见飞书文档教程：

👉 [《小智 AI 聊天机器人百科全书》](https://ccnphfhqs21z.feishu.cn/wiki/F5krwD16viZoF0kKkvDcrZNYnhb?from=from_copylink)

面包板效果图如下：

![面包板效果图](docs/v1/wiring2.jpg)

### 支持 70 多个开源硬件（仅展示部分）

- <a href="https://oshwhub.com/li-chuang-kai-fa-ban/li-chuang-shi-zhan-pai-esp32-s3-kai-fa-ban" target="_blank" title="立创·实战派 ESP32-S3 开发板">立创·实战派 ESP32-S3 开发板</a>
- <a href="https://github.com/espressif/esp-box" target="_blank" title="乐鑫 ESP32-S3-BOX3">乐鑫 ESP32-S3-BOX3</a>
- <a href="https://docs.m5stack.com/zh_CN/core/CoreS3" target="_blank" title="M5Stack CoreS3">M5Stack CoreS3</a>
- <a href="https://docs.m5stack.com/en/atom/Atomic%20Echo%20Base" target="_blank" title="AtomS3R + Echo Base">M5Stack AtomS3R + Echo Base</a>
- <a href="https://gf.bilibili.com/item/detail/1108782064" target="_blank" title="神奇按钮 2.4">神奇按钮 2.4</a>
- <a href="https://www.waveshare.net/shop/ESP32-S3-Touch-AMOLED-1.8.htm" target="_blank" title="微雪电子 ESP32-S3-Touch-AMOLED-1.8">微雪电子 ESP32-S3-Touch-AMOLED-1.8</a>
- <a href="https://github.com/Xinyuan-LilyGO/T-Circle-S3" target="_blank" title="LILYGO T-Circle-S3">LILYGO T-Circle-S3</a>
- <a href="https://oshwhub.com/tenclass01/xmini_c3" target="_blank" title="虾哥 Mini C3">虾哥 Mini C3</a>
- <a href="https://oshwhub.com/movecall/cuican-ai-pendant-lights-up-y" target="_blank" title="Movecall CuiCan ESP32S3">璀璨·AI 吊坠</a>
- <a href="https://github.com/WMnologo/xingzhi-ai" target="_blank" title="无名科技Nologo-星智-1.54">无名科技 Nologo-星智-1.54TFT</a>
- <a href="https://www.seeedstudio.com/SenseCAP-Watcher-W1-A-p-5979.html" target="_blank" title="SenseCAP Watcher">SenseCAP Watcher</a>
- <a href="https://www.bilibili.com/video/BV1BHJtz6E2S/" target="_blank" title="ESP-HI 超低成本机器狗">ESP-HI 超低成本机器狗</a>

<div style="display: flex; justify-content: space-between;">
  <a href="docs/v1/lichuang-s3.jpg" target="_blank" title="立创·实战派 ESP32-S3 开发板">
    <img src="docs/v1/lichuang-s3.jpg" width="240" />
  </a>
  <a href="docs/v1/espbox3.jpg" target="_blank" title="乐鑫 ESP32-S3-BOX3">
    <img src="docs/v1/espbox3.jpg" width="240" />
  </a>
  <a href="docs/v1/m5cores3.jpg" target="_blank" title="M5Stack CoreS3">
    <img src="docs/v1/m5cores3.jpg" width="240" />
  </a>
  <a href="docs/v1/atoms3r.jpg" target="_blank" title="AtomS3R + Echo Base">
    <img src="docs/v1/atoms3r.jpg" width="240" />
  </a>
  <a href="docs/v1/magiclick.jpg" target="_blank" title="神奇按钮 2.4">
    <img src="docs/v1/magiclick.jpg" width="240" />
  </a>
  <a href="docs/v1/waveshare.jpg" target="_blank" title="微雪电子 ESP32-S3-Touch-AMOLED-1.8">
    <img src="docs/v1/waveshare.jpg" width="240" />
  </a>
  <a href="docs/v1/lilygo-t-circle-s3.jpg" target="_blank" title="LILYGO T-Circle-S3">
    <img src="docs/v1/lilygo-t-circle-s3.jpg" width="240" />
  </a>
  <a href="docs/v1/xmini-c3.jpg" target="_blank" title="虾哥 Mini C3">
    <img src="docs/v1/xmini-c3.jpg" width="240" />
  </a>
  <a href="docs/v1/movecall-cuican-esp32s3.jpg" target="_blank" title="CuiCan">
    <img src="docs/v1/movecall-cuican-esp32s3.jpg" width="240" />
  </a>
  <a href="docs/v1/wmnologo_xingzhi_1.54.jpg" target="_blank" title="无名科技Nologo-星智-1.54">
    <img src="docs/v1/wmnologo_xingzhi_1.54.jpg" width="240" />
  </a>
  <a href="docs/v1/sensecap_watcher.jpg" target="_blank" title="SenseCAP Watcher">
    <img src="docs/v1/sensecap_watcher.jpg" width="240" />
  </a>
  <a href="docs/v1/esp-hi.jpg" target="_blank" title="ESP-HI 超低成本机器狗">
    <img src="docs/v1/esp-hi.jpg" width="240" />
  </a>
</div>

## 软件

### 固件烧录

新手第一次操作建议先不要搭建开发环境，直接使用免开发环境烧录的固件。

固件默认接入 [xiaozhi.me](https://xiaozhi.me) 官方服务器，个人用户注册账号可以免费使用 Qwen 实时模型。

👉 [新手烧录固件教程](https://ccnphfhqs21z.feishu.cn/wiki/Zpz4wXBtdimBrLk25WdcXzxcnNS)

### 开发环境

- Cursor 或 VSCode
- 安装 ESP-IDF 插件，选择 SDK 版本 5.4 或以上
- Linux 比 Windows 更好，编译速度快，也免去驱动问题的困扰
- 本项目使用 Google C++ 代码风格，提交代码时请确保符合规范

### 开发者文档

- [自定义开发板指南](main/boards/README.md) - 学习如何为小智 AI 创建自定义开发板
- [MCP 协议物联网控制用法说明](docs/mcp-usage.md) - 了解如何通过 MCP 协议控制物联网设备
- [MCP 协议交互流程](docs/mcp-protocol.md) - 设备端 MCP 协议的实现方式
- [MQTT + UDP 混合通信协议文档](docs/mqtt-udp.md)
- [一份详细的 WebSocket 通信协议文档](docs/websocket.md)

## 大模型配置

如果你已经拥有一个小智 AI 聊天机器人设备，并且已接入官方服务器，可以登录 [xiaozhi.me](https://xiaozhi.me) 控制台进行配置。

👉 [后台操作视频教程（旧版界面）](https://www.bilibili.com/video/BV1jUCUY2EKM/)

## 相关开源项目

在个人电脑上部署服务器，可以参考以下第三方开源的项目：

- [xinnan-tech/xiaozhi-esp32-server](https://github.com/xinnan-tech/xiaozhi-esp32-server) Python 服务器
- [joey-zhou/xiaozhi-esp32-server-java](https://github.com/joey-zhou/xiaozhi-esp32-server-java) Java 服务器
- [AnimeAIChat/xiaozhi-server-go](https://github.com/AnimeAIChat/xiaozhi-server-go) Golang 服务器

使用小智通信协议的第三方客户端项目：

- [huangjunsen0406/py-xiaozhi](https://github.com/huangjunsen0406/py-xiaozhi) Python 客户端
- [TOM88812/xiaozhi-android-client](https://github.com/TOM88812/xiaozhi-android-client) Android 客户端
- [100askTeam/xiaozhi-linux](http://github.com/100askTeam/xiaozhi-linux) 百问科技提供的 Linux 客户端
- [78/xiaozhi-sf32](https://github.com/78/xiaozhi-sf32) 思澈科技的蓝牙芯片固件
- [QuecPython/solution-xiaozhiAI](https://github.com/QuecPython/solution-xiaozhiAI) 移远提供的 QuecPython 固件

## Star History

<a href="https://star-history.com/#78/xiaozhi-esp32&Date">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=78/xiaozhi-esp32&type=Date&theme=dark" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=78/xiaozhi-esp32&type=Date" />
   <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=78/xiaozhi-esp32&type=Date" />
 </picture>
</a>

</details>
