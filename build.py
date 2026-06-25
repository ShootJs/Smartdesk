import subprocess
import sys
import time
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class BuildHandler(FileSystemEventHandler):
    def __init__(self):
        self._last_build = 0

    def on_modified(self, event):
        if event.is_directory:
            return

        src_path = Path(event.src_path)
        if src_path.suffix == ".py" and src_path.name != "build.py":
            now = time.time()
            if now - self._last_build > 2:
                self._last_build = now
                print(f"\n[Watch] 检测到变更: {src_path.name}")
                self.run_build()

    def run_build(self):
        print("[Build] 开始打包...")
        result = subprocess.run(
            [sys.executable, "-m", "PyInstaller", "build.spec", "--clean"],
            cwd=str(Path(__file__).parent),
        )
        if result.returncode == 0:
            print("[Build] 打包成功! 输出: dist/SmartDesk.exe")
        else:
            print("[Build] 打包失败!")


def build():
    print("[Build] 开始打包 SmartDesk...")
    result = subprocess.run(
        [sys.executable, "-m", "PyInstaller", "build.spec", "--clean"],
        cwd=str(Path(__file__).parent),
    )
    if result.returncode == 0:
        print("[Build] 打包成功! 输出: dist/SmartDesk.exe")
    else:
        print("[Build] 打包失败!")
    return result.returncode


def watch():
    print("[Watch] 监听文件变更，按 Ctrl+C 停止...")
    handler = BuildHandler()
    observer = Observer()
    observer.schedule(handler, str(Path(__file__).parent), recursive=True)
    observer.start()

    handler.run_build()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "watch":
        watch()
    else:
        build()
