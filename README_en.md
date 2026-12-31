# Bumblebee ESP32-S3 · OpenAI Live Voice Speaker

[中文](README.md) | **English** | [日本語](README_ja.md)

The `openai` branch targets the [MZ33-JJYX-S3-7014](firmware/doit/MZ33-JJYX-S3-7014). The speaker connects directly to OpenAI Live over Wi-Fi using WebRTC or WebSocket. The home screen shows live captions for both sides of the conversation. No relay server is required.

![Bumblebee speaker with a 7014 voice processor and an ESP32-S3 for connectivity and touchscreen controls](docs/intro.png)

## First build and flash

**Pass [`live.cfg`](firmware/doit/MZ33-JJYX-S3-7014/live.cfg) to every `idf.py` command.** The separate `build.cfg` builds the Xiaozhi firmware. The Live build skips Xiaozhi activation, startup OTA checks and MCP tool registration. Use the buttons to control Bluetooth and TF card playback.

### 1. Prepare the dependencies

Install Git, activate ESP-IDF 5.5.4 and obtain an API key for a project with access to the models listed below. Run these commands from the repository root. Both transports use the setup script to download the pinned SDK and dependencies into `.live/`.

```bash
python scripts/prepare_live.py
idf.py @firmware/doit/MZ33-JJYX-S3-7014/live.cfg menuconfig
```

### 2. Configure the connection

Open **Xiaozhi Assistant**, set the following options, then save and exit.

| Option | Value |
| --- | --- |
| OpenAI Live Transport | WebRTC is the default. Try WebSocket (WSS) if your network restricts UDP. |
| OpenAI Base URL | Defaults to `https://api.openai.com/v1`. For a custom gateway, enter an HTTPS URL including the version path. |
| OpenAI API Key | Enter the key without spaces or the `Bearer ` prefix. |

**For private development only.** The device sends the key to the configured service. Use a trusted endpoint and a key issued by that service. The key is stored in plain text in `sdkconfig.live`, may remain in `sdkconfig.live.old` and is embedded in the firmware. Keep these files, `build-live/`, firmware images and flash backups private.

### Display language

In **Xiaozhi Assistant → Default Language**, select **English** (`CONFIG_LANGUAGE_EN_US=y`) or **Chinese** (`CONFIG_LANGUAGE_ZH_CN=y`), then save, rebuild and flash. This controls the device interface and local prompts. Live captions display the original text from the service.

Each language keeps its text in the `strings` section of `main/assets/locales/<locale>/language.json`. To translate a language already in the menu, use the keys in [English](main/assets/locales/en-US/language.json) and [Chinese](main/assets/locales/zh-CN/language.json). Preserve placeholders such as `%d` and `%u` in order. Missing keys fall back to English. The build generates one header for the C pages and C++ application, so translations require no page changes. Check font coverage for additional scripts.

### 3. Build, flash and monitor

Connect the speaker with a USB data cable and run the following command from the repository root. Press `Ctrl+]` to exit the serial monitor.

```bash
idf.py @firmware/doit/MZ33-JJYX-S3-7014/live.cfg build flash monitor
```

To build without flashing, run the following command.

```bash
idf.py @firmware/doit/MZ33-JJYX-S3-7014/live.cfg build
```

### 4. Start a conversation

1. On first use, connect your phone to the Wi-Fi hotspot shown on the screen. Open the setup page as prompted, select your home network and enter its password.
2. On the home screen, press Power or say the wake word. Wait for **Live** before speaking.
3. The caption at the bottom shows the latest speaker’s words. Long lines scroll. When voices overlap, the display follows the most recent transcript update.
4. Press Power again to end the session. **The microphone streams continuously during a session and API charges may apply.**

## Transports and voice settings

Both transports use the same Base URL. For example, enter `https://voice.example.com/v1`. The firmware appends `/live/sessions` automatically.

| Transport | Connection | Network requirements |
| --- | --- | --- |
| [WebRTC](https://github.com/openai/openai-live-esp32) | `POST https://voice.example.com/v1/live/sessions` | HTTPS sets up the session. WebRTC audio requires UDP. |
| [WebSocket](https://developers.openai.com/api/docs/guides/voice-websockets?api=live) | `wss://voice.example.com/v1/live/sessions` | Events and two-way audio share a single TLS connection. The gateway must support Live. |

| Firmware setting | Current value |
| --- | --- |
| Voice model | `gpt-live-1.2` |
| Responses model for delegated questions | `gpt-6-luna` |
| Voice | `marin` |
| Instructions | Reply briefly in the user’s language and delegate questions when needed. |

After changing the transport, URL or key in `menuconfig`, save, rebuild and flash. The models, voice and instructions are defined in code. WebRTC uses the [SDK](https://github.com/openai/openai-live-esp32) voice model and voice. The [session setup](main/protocols/openai_live.cc) supplies the instructions and delegation model. WebSocket defines all four settings in [`kLiveStart`](main/protocols/live_ws_events.h).

## Configuration files and troubleshooting

[`live.cfg`](firmware/doit/MZ33-JJYX-S3-7014/live.cfg) selects `sdkconfig.live` in the repository root. The build produces `build-live/xiaozhi.bin` and `build-live/doit_assets.bin`. If the configuration is missing, ESP-IDF generates it from the project, chip, board and [Live defaults](firmware/doit/MZ33-JJYX-S3-7014/sdkconfig.defaults.live). Existing settings take precedence. To restore defaults, back up and move aside `sdkconfig.live`, then repeat the `menuconfig` step and enter your key again.

| Symptom | What to check |
| --- | --- |
| No `sdkconfig` or Live menu | Pass `@firmware/doit/MZ33-JJYX-S3-7014/live.cfg` and look for `sdkconfig.live`. |
| Missing Live components | Activate ESP-IDF and rerun `python scripts/prepare_live.py`. |
| Stuck connecting | Check Wi-Fi, the key, model access and Base URL. If WebRTC signaling succeeds but audio fails, check UDP or try WSS. |
| WebSocket upgrade fails | Check that the gateway supports Live WebSocket upgrades. A Realtime-only gateway is incompatible. |
| Audio works but captions are missing | Return to the home screen and check that the service sends `session.input_transcript.delta` and `session.output_transcript.delta`. See the [audio and caption pipeline](main/audio/README.md). |

## Controls

| Button | Home screen | Music screen |
| --- | --- | --- |
| Press Power | Start or end a conversation. If the volume bar is visible, the first press dismisses it. | Play or pause |
| Press Mode | Open the music screen | Pause playback and return home |
| Double-press Mode | — | Switch between Bluetooth and the TF card |
| Press + / − | Raise / lower the volume | Raise / lower the volume |
| Hold + / − | — | Previous / next track |

## Hardware and firmware

| Component | Configuration |
| --- | --- |
| Controller and memory | ESP32-S3, 16 MB flash, PSRAM enabled |
| Display and touch | 360 × 360 LCD, JD9855 display driver, CST816D touch controller |
| Audio | The 7014 connects over UART. The VB driver uses 16 kHz audio and the Live SDK uses 24 kHz mono PCM. |
| Assets | The [partition table](firmware/doit/MZ33-JJYX-S3-7014/16m_mz33.csv) reserves 10 MiB for `doit_assets`. |

See the [pin assignments](firmware/doit/MZ33-JJYX-S3-7014/config.h), [board defaults](firmware/doit/MZ33-JJYX-S3-7014/sdkconfig.defaults.board) and [board initialization and button handlers](firmware/doit/MZ33-JJYX-S3-7014/mz33_s3_701.cc). The build packages the [bundled assets](firmware/doit/MZ33-JJYX-S3-7014/assets/SYS) into `doit_assets.bin`.

## Credits

The firmware builds on [Xiaozhi ESP32](https://github.com/78/xiaozhi-esp32) and the [OpenAI Live ESP32 SDK](https://github.com/openai/openai-live-esp32). This project uses the [MIT License](LICENSE).

## Contact us

Get in touch to discuss technical questions, custom hardware or business partnerships.

- Email [lihonggang@doit.am](mailto:lihonggang@doit.am)
- Where to buy
  1. [DOIT](https://www.doiting.com/product/ai-speaker)
  2. [Taobao](https://item.taobao.com/item.htm?abbucket=0&id=1106259343032)

Scan the QR code to connect on WeChat.

![WeChat contact QR code](docs/wechat_qrcode.jpg)

We welcome discussions about ESP32, AI hardware and embedded systems development.
