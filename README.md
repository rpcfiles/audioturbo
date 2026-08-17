# ⚡ AudioTurbo

> A lightning-fast, zero-bloat native Windows audio player designed to run completely headless with instant file association support, a dynamic system tray interface, and a microscopic resource footprint.

![AudioTurbo Tray Preview](play.ico) <!-- You can replace or add a screenshot here later -->

---

## ✨ Highlights

* **🚀 Microscopic Footprint:** C++ executable wrapper sits at a mere **124 KB**, completely bypassing heavy electron or framework-based runtimes.
* **💤 Zero Idle CPU Usage:** Leverages a native event-driven Win32 message pump (`GetMessageW`), consuming **0% CPU** while idling in the system tray.
* **🔄 Smart Single-Instance Execution:** Double-clicking new audio files automatically handles cleanup, seamlessly swapping tracks with zero overlapping audio processes or tray clutter.
* **🎛️ Dynamic System Tray Integration:** Features real-time play/pause state swapping, custom context menus, and direct hardware-level OS audio control via MCI (`winmm.dll`).

---

## 🛠️ Tech Stack

* **Core Wrapper:** C++17 (Win32 API, `shellapi.h`) compiled via CMake & MinGW.
* **Audio & UI Controller:** Python (`pythonw.exe`) running completely headless in the background via `ctypes`.
* **Audio Routing:** Native Windows Media Control Interface (MCI).

---

## 💾 Installation & Setup

1. Clone or download the latest release from the [Releases page](../../releases).
2. Place `audioturbo.exe`, `audioturbo.pyw`, `play.ico`, and `pause.ico` into your preferred application directory.
3. Right-click any `.mp3` file on your system, select **"Open with" > "Choose another app"**, browse to `audioturbo.exe`, and check **"Always use this app to open .mp3 files"**.

---

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.