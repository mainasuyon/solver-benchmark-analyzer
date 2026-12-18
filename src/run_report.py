import sys
import re
import sqlite3
from pathlib import Path
import unicodedata


def get_display_width(text: str) -> int:
    width = 0
    for ch in str(text):
        # 全角文字（F, W, A）なら幅2、半角なら幅1として数える
        if unicodedata.east_asian_width(ch) in ("F", "W", "A"):
            width += 2
        else:
            width += 1
    return width


def pad_text(text: str, target_width: int, align_right: bool = False) -> str:
    s = str(text)
    padding = " " * (target_width - get_display_width(s))
    return (padding + s) if align_right else (s + padding)


def print_table(title: str, headers: list, rows: list) -> None:
    print(f"\n=== {title} ===")
    if not rows:
        print("データがありません。")
        return

    # 各列の最大表示幅を計算（ヘッダーと全データ行を比較）
    col_widths = [get_display_width(h) for h in headers]
    for row in rows:
        for i, val in enumerate(row):
            col_widths[i] = max(col_widths[i], get_display_width(val))

    # 1. ヘッダー行の出力
    header_line = "| " + " | ".join(pad_text(h, col_widths[i]) for i, h in enumerate(headers)) + " |"
    print(header_line)

    # 2. 区切り線の出力（Markdownテーブル互換の形式）
    sep_line = "|-" + "-|-".join("-" * w for w in col_widths) + "-|"
    print(sep_line)

    # 3. データ行の出力（intやfloatなら右寄せにする）
    for row in rows:
        cells = []
        for i, val in enumerate(row):
            is_num = isinstance(val, (int, float))
            cells.append(pad_text(val, col_widths[i], align_right=is_num))
        print("| " + " | ".join(cells) + " |")


def main(db_path: Path ,summary_path:Path , detail_path:Path) -> None:
    if not db_path.exists():
        sys.exit(f"エラー: データベースのファイルが見つかりません ({db_path})")
    if not summary_path.exists():
        sys.exit(f"エラー: 結果のサマリー表示のSQLが見つかりません ({summary_path})")
    if not detail_path.exists():
        sys.exit(f"エラー: 結果の詳細表示のSQLが見つかりません ({detail_path})")

    with sqlite3.connect(db_path) as conn:
        summary_sql = summary_path.read_text(encoding="utf-8")
        detail_sql = detail_path.read_text(encoding="utf-8")
        cursor = conn.execute(summary_sql)
        headers = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        print_table("サイズ別 総合歩留まりサマリー", headers, rows)

        cursor = conn.execute(detail_sql)
        headers = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        print_table("サイズ、問題別 詳細表示", headers, rows)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(f"使い方: python {sys.argv[0]} benchmark.db sql/summary_by_size.sql sql/detail_by_problem.sql")
    main(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]))
