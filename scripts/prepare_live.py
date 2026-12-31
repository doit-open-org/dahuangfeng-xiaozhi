"""在独立目录准备 OpenAI Live 的 ESP-IDF 组件。"""

import os
import subprocess
import sys
from pathlib import Path

# 固定 SDK 及其 WebRTC 依赖，避免上游接口漂移。
REVISION = "4d7aacd963479d09f14b685946e8e4d0c42b8fa2"
cache = Path(__file__).resolve().parents[1] / ".live"
sdk = cache / "sdk"

if not os.environ.get("IDF_PATH"):
    sys.exit("请先激活 ESP-IDF 环境")
if not sdk.exists():
    subprocess.run(["git", "init", str(sdk)], check=True)
if not (sdk / "tools/prepare_peer.py").exists():
    subprocess.run(["git", "fetch", "--depth=1", "https://github.com/openai/openai-live-esp32.git", REVISION], cwd=sdk, check=True)
    subprocess.run(["git", "checkout", "--detach", REVISION], cwd=sdk, check=True)
if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=sdk, text=True).strip() != REVISION:
    sys.exit("Live SDK 版本不匹配，请移走 .live/sdk 后重试")

# gmf_audio 已引入 2.5 系列，保留 SDK 的 CMake 依赖，跳过冲突的 2.4.1 版本约束。
manifest = sdk / "components/live_esp32/idf_component.yml"
if manifest.exists():
    manifest.rename(manifest.with_name("upstream.yml"))
subprocess.run([sys.executable, sdk / "tools/prepare_peer.py", cache / "deps"], check=True)

# SDK 已将两个读写锁改为 NULL 默认属性。IDF 5.5.4 未实现剩余的空闲属性初始化和销毁接口。
pcb = cache / "deps/usrsctp/usrsctplib/netinet/sctp_pcb.c"
source = pcb.read_text()
for action in ("init", "destroy"):
    source = source.replace(f"pthread_rwlockattr_{action}(&SCTP_BASE_VAR(rwlock_attr));", "")
pcb.write_text(source)
