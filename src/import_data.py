import sys
import re
import sqlite3
from pathlib import Path

DB_PATH = Path("benchmark.db")
SCHEMA_PATH = Path("sql/schema.sql")


def read_table(path : str):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    problems_table = []
    trials_table = []

    data_rows = [line.split("\t") for line in lines if "sample" in line]

    trial_id = 1
    for problem_id , row in enumerate(data_rows,start=1):
        file_name = row[0]
        size_match = re.search(r"(\d+x+\d+)",file_name)
        grid_size = size_match.group(1) if size_match else "unknown"
        theoretical_min = int(row[-1])

        problems_table.append((problem_id, file_name, grid_size, theoretical_min))

        for trial_no, val in enumerate(row[1:11], start=1):
            trials_table.append((trial_id, problem_id, trial_no, int(val)))
            trial_id += 1

    return problems_table, trials_table


def save_to_db(db_path: Path, schema_path: Path, problems: list, trials: list) -> None:
    schema_sql = schema_path.read_text(encoding="utf-8")

    # with文を使うことで正常終了時は自動COMMIT、エラー時は自動ROLLBACKされる
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        
        # 再実行時に重複エラーにならないよう既存テーブルを削除して再作成
        conn.executescript(
            """
            DROP TABLE IF EXISTS trials;
            DROP TABLE IF EXISTS problems;
            """
        )
        conn.executescript(schema_sql)

        # executemanyで安全かつ高速に一括INSERT（SQLインジェクション対策にもなる）
        conn.executemany(
            """
            INSERT INTO problems (problem_id, file_name, grid_size, theoretical_min)
            VALUES (?, ?, ?, ?);
            """,
            problems,
        )
        conn.executemany(
            """
            INSERT INTO trials (trial_id, problem_id, trial_no, clue_count)
            VALUES (?, ?, ?, ?);
            """,
            trials,
        )


def main(tsv_path: str) -> None:
    if not SCHEMA_PATH.exists():
        sys.exit(f"エラー: スキーマファイルが見つかりません ({SCHEMA_PATH})")

    p_table, t_table = read_table(tsv_path)
    save_to_db(DB_PATH, SCHEMA_PATH, p_table, t_table)
    print(f"DB登録完了: {DB_PATH} (問題数: {len(p_table)}件, 試行数: {len(t_table)}件)")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(f"使い方: python {sys.argv[0]} 試行結果生データ.tsv")
    main(sys.argv[1])
