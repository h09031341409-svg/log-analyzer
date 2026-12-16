import argparse
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


# 1. 面向对象设计（数据模型类）：把每行杂乱的日志文本，封装成结构化的对象
@dataclass
class LogEntry:
    timestamp: str  # <-- 类型标注：声明必须是字符串
    level: str
    message: str


# 2. 面向对象设计（业务处理类）：专门负责读取、解析和过滤日志
class LogAnalyzer:
    # 匹配格式：2026-12-16 10:05:12 [ERROR] Database connection failed
    LOG_PATTERN = re.compile(
        r"^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\s+\[(\w+)\]\s+(.*)$"
    )

    def __init__(self, file_path: Path) -> None:
        self.file_path: Path = file_path
        self.entries: list[LogEntry] = []  # <-- 类型标注：存放 LogEntry 对象的列表

    def load_and_parse(self) -> None:
        """读取文件并把每一行转换成 LogEntry 对象"""
        if not self.file_path.exists():
            raise FileNotFoundError(f"找不到日志文件: {self.file_path}")

        with self.file_path.open("r", encoding="utf-8") as f:
            for line in f:
                entry: Optional[LogEntry] = self._parse_line(line.strip())
                if entry is not None:
                    self.entries.append(entry)

    def _parse_line(self, line: str) -> Optional[LogEntry]:
        """用正则拆解单行文本"""
        match = self.LOG_PATTERN.match(line)
        if not match:
            return None
        return LogEntry(
            timestamp=match.group(1),
            level=match.group(2),
            message=match.group(3),
        )

    def filter_by_level(self, target_level: str) -> list[LogEntry]:
        """按日志级别过滤，返回匹配的对象列表"""
        return [
            entry
            for entry in self.entries
            if entry.level.upper() == target_level.upper()
        ]


# 3. 命令行参数解析入口
def parse_cli_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="本地日志解析命令行工具")
    parser.add_argument(
        "--file", type=Path, required=True, help="日志文件路径 (例如: app.log)"
    )
    parser.add_argument(
        "--level", type=str, default="ERROR", help="要过滤的日志级别 (默认: ERROR)"
    )
    return parser.parse_args()


def main() -> None:
    args = parse_cli_args()

    # 实例化分析器对象并调用方法
    analyzer = LogAnalyzer(file_path=args.file)
    analyzer.load_and_parse()
    matched_logs = analyzer.filter_by_level(target_level=args.level)

    print(f"=== 共解析 {len(analyzer.entries)} 条日志，匹配 [{args.level}] 的有 {len(matched_logs)} 条 ===")
    for log in matched_logs:
        print(f"[{log.timestamp}] {log.message}")


if __name__ == "__main__":
    main()