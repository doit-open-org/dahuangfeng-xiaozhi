# OpenAI Live audio on the MZ33-JJYX-S3-7014

For setup, transport selection and flashing, see [中文](../../README.md) · [English](../../README_en.md) · [日本語](../../README_ja.md).

The [7014 front end](../../firmware/doit/MZ33-JJYX-S3-7014/mz33_s3_701.cc) handles wake word detection and communicates with the ESP32-S3 over UART. The [VB codec](codecs/vb_audio_codec.cc) uses 16 kHz for capture and playback. Both Live transports exchange 24 kHz mono PCM16 with the firmware.

## Microphone to OpenAI

1. The 7014 encodes microphone audio as Opus. In [AudioService](audio_service.cc), `AudioInputTask` reads each packet at its actual byte length and places it in `audio_send_queue_`.
2. The [application loop](../application.cc) drains that queue. Once the session is active, [OpenAiLive](../protocols/openai_live.cc) forwards packets to [LiveMic](../protocols/live_mic.h). Its four-packet queue drops the oldest packet when full to limit latency.
3. The transport reads 480 samples every 20 ms. `LiveMic` decodes Opus directly at 24 kHz, carries unused samples into the next read and fills any shortfall with silence.

| Transport | Audio and session handling |
| --- | --- |
| WebRTC (default) | The Live ESP32 SDK calls `ReadAudio` and `WriteAudio`. The read callback paces capture so packet arrival times on UART do not set the network clock. |
| [WebSocket](../protocols/live_websocket.cc) | The `live_ws` task handles TLS, session events and audio. After `session.started`, it sends Base64 PCM in `session.input_audio.append` and decodes `session.output_audio.delta`. The [event parser](../protocols/live_ws_events.h) saves partial 2.5 ms blocks for the next message. |

## OpenAI to speaker

Both transports call `WriteAudio`. `AudioService::PushLivePcm` splits each batch into chunks of at most 20 ms and queues them in `audio_decode_queue_`. It waits up to 500 ms for space for the entire batch to avoid partial playback.

`OpusCodecTask` resamples Live PCM from 24 kHz to 16 kHz using a dedicated resampler so local prompts can change sample rates independently. `AudioOutputTask` drains `audio_playback_queue_` and writes PCM to the 7014. Closing the session blocks new writes and clears both playback queues.

## On-screen captions

The WebRTC SDK and WebSocket parser collect `session.input_transcript.delta` for the user and `session.output_transcript.delta` for the assistant. Both use the SDK’s caption grouping rules.

While listening, the application loop calls `OpenAiLive::Poll` at most once every 100 ms. When the transcript changes, it sends the latest speaker’s most recent text block to the [home screen](../../ui/page/home/vw_home.c). This keeps display updates off the network tasks. The single caption line can skip intermediate text when speakers alternate quickly.
