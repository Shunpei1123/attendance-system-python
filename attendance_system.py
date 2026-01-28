#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
簡単な出席管理システム
各個人に番号を割り当て、数字入力で出席を記録する
"""

import os
import csv
import webbrowser
from datetime import datetime
from typing import Dict, List, Tuple

# 出席データを保存するCSVファイル
ATTENDANCE_FILE = 'attendance_records.csv'
# 個人情報を保存するCSVファイル
MEMBERS_FILE = 'members.csv'
# HTML レポートファイル
HTML_REPORT_FILE = 'attendance_report.html'


class AttendanceSystem:
    """出席管理システムのメインクラス"""
    
    def __init__(self):
        self.members: Dict[int, str] = {}
        self.load_members()
        self.ensure_attendance_file()
    
    def load_members(self) -> None:
        """members.csv から個人情報を読み込む"""
        if not os.path.exists(MEMBERS_FILE):
            print(f"'{MEMBERS_FILE}' が見つかりません。")
            print("新しく作成してください。")
            return
        
        try:
            with open(MEMBERS_FILE, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                next(reader)  # ヘッダーをスキップ
                for row in reader:
                    if len(row) >= 2:
                        try:
                            member_id = int(row[0])
                            member_name = row[1]
                            self.members[member_id] = member_name
                        except ValueError:
                            continue
            print(f"{len(self.members)} 人の個人情報を読み込みました。")
        except Exception as e:
            print(f"エラー: {e}")
    
    def ensure_attendance_file(self) -> None:
        """出席記録ファイルが存在しなければ作成する"""
        if not os.path.exists(ATTENDANCE_FILE):
            with open(ATTENDANCE_FILE, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['ID', '名前', '入室時刻'])
    
    def record_attendance(self, member_id: int) -> bool:
        """出席を記録する"""
        if member_id not in self.members:
            print(f"エラー: ID {member_id} は登録されていません。")
            return False
        
        member_name = self.members[member_id]
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        try:
            with open(ATTENDANCE_FILE, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([member_id, member_name, current_time])
            
            print(f"✓ 記録完了: {member_name} ({current_time})")
            return True
        except Exception as e:
            print(f"エラー: {e}")
            return False
    
    def add_member(self, member_id: int, member_name: str) -> bool:
        """新しい個人を追加する"""
        if member_id in self.members:
            print(f"エラー: ID {member_id} は既に登録されています。")
            return False
        
        self.members[member_id] = member_name
        
        try:
            # members.csv に追加
            with open(MEMBERS_FILE, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([member_id, member_name])
            
            print(f"✓ 追加完了: {member_name} (ID: {member_id})")
            return True
        except Exception as e:
            print(f"エラー: {e}")
            return False
    
    def list_members(self) -> None:
        """登録されている個人一覧を表示"""
        if not self.members:
            print("登録されている個人はいません。")
            return
        
        print("\n=== 登録メンバー一覧 ===")
        for member_id in sorted(self.members.keys()):
            print(f"ID: {member_id:3d} - {self.members[member_id]}")
        print()
    
    def view_attendance_records(self) -> None:
        """出席記録を表示"""
        if not os.path.exists(ATTENDANCE_FILE):
            print("出席記録がありません。")
            return
        
        try:
            with open(ATTENDANCE_FILE, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                rows = list(reader)
            
            if len(rows) <= 1:
                print("出席記録がありません。")
                return
            
            print("\n=== 出席記録 ===")
            print(f"{'ID':<5} {'名前':<15} {'入室時刻':<20}")
            print("-" * 42)
            
            for row in rows[1:]:
                if len(row) >= 3:
                    print(f"{row[0]:<5} {row[1]:<15} {row[2]:<20}")
            print()
        except Exception as e:
            print(f"エラー: {e}")
    
    def run_interactive(self) -> None:
        """対話型モード"""
        print("\n=== 出席管理システム ===")
        print("コマンド:")
        print("  数字     : 出席を記録 (例: 1, 2, 3...)")
        print("  'l'      : メンバー一覧表示")
        print("  'r'      : 出席記録を表示")
        print("  'a'      : 新しいメンバーを追加")
        print("  'h'      : HTMLレポートを生成")
        print("  'o'      : HTMLレポートをブラウザで開く")
        print("  'q'      : 終了")
        print()
        
        while True:
            try:
                user_input = input("入力してください: ").strip()
                
                if user_input.lower() == 'q':
                    print("終了します。")
                    break
                elif user_input.lower() == 'l':
                    self.list_members()
                elif user_input.lower() == 'r':
                    self.view_attendance_records()
                elif user_input.lower() == 'a':
                    self._add_member_interactive()
                elif user_input.lower() == 'h':
                    self.generate_html_report()
                elif user_input.lower() == 'o':
                    self.open_html_report()
                elif user_input.isdigit():
                    member_id = int(user_input)
                    self.record_attendance(member_id)
                else:
                    print("無効な入力です。")
            
            except KeyboardInterrupt:
                print("\n終了します。")
                break
            except Exception as e:
                print(f"エラー: {e}")
    
    def _add_member_interactive(self) -> None:
        """対話型でメンバーを追加"""
        try:
            member_id = int(input("メンバーID (数字): "))
            member_name = input("メンバー名: ").strip()
            
            if not member_name:
                print("エラー: メンバー名が空です。")
                return
            
            self.add_member(member_id, member_name)
        except ValueError:
            print("エラー: IDは数字で入力してください。")
        except Exception as e:
            print(f"エラー: {e}")
    
    def generate_html_report(self) -> bool:
        """出席記録をHTMLレポートとして生成"""
        if not os.path.exists(ATTENDANCE_FILE):
            print("出席記録がありません。")
            return False
        
        try:
            with open(ATTENDANCE_FILE, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                rows = list(reader)
            
            if len(rows) <= 1:
                print("出席記録がありません。")
                return False
            
            # HTMLレポート生成
            html_content = """<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>出席管理レポート</title>
    <style>
        body {
            font-family: 'Arial', 'Segoe UI', sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }
        .container {
            max-width: 900px;
            margin: 0 auto;
            background-color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            border-bottom: 3px solid #4CAF50;
            padding-bottom: 10px;
        }
        .report-info {
            background-color: #f9f9f9;
            padding: 10px;
            border-left: 4px solid #4CAF50;
            margin-bottom: 20px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        th {
            background-color: #4CAF50;
            color: white;
            padding: 12px;
            text-align: left;
            font-weight: bold;
        }
        tr:nth-child(even) {
            background-color: #f9f9f9;
        }
        tr:hover {
            background-color: #f0f0f0;
        }
        td {
            padding: 12px;
            border-bottom: 1px solid #ddd;
        }
        .footer {
            margin-top: 20px;
            text-align: center;
            color: #666;
            font-size: 12px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📋 出席管理レポート</h1>
        <div class="report-info">
            <p><strong>生成日時:</strong> {generated_time}</p>
            <p><strong>記録件数:</strong> {total_records} 件</p>
        </div>
        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>名前</th>
                    <th>入室時刻</th>
                </tr>
            </thead>
            <tbody>
{table_rows}
            </tbody>
        </table>
        <div class="footer">
            <p>このレポートは自動生成されました。</p>
        </div>
    </div>
</body>
</html>"""
            
            # テーブル行を生成
            table_rows = ""
            for row in rows[1:]:
                if len(row) >= 3:
                    table_rows += f"""                <tr>
                    <td>{row[0]}</td>
                    <td>{row[1]}</td>
                    <td>{row[2]}</td>
                </tr>
"""
            
            # レポート情報を挿入
            generated_time = datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')
            total_records = len(rows) - 1
            
            html_content = html_content.format(
                generated_time=generated_time,
                total_records=total_records,
                table_rows=table_rows
            )
            
            # HTMLファイルに書き込み
            with open(HTML_REPORT_FILE, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            print(f"✓ HTMLレポートを生成しました: {HTML_REPORT_FILE}")
            return True
        
        except Exception as e:
            print(f"エラー: {e}")
            return False
    
    def open_html_report(self) -> None:
        """HTMLレポートをブラウザで開く"""
        if not os.path.exists(HTML_REPORT_FILE):
            print(f"'{HTML_REPORT_FILE}' が見つかりません。")
            print("先に 'h' コマンドでレポートを生成してください。")
            return
        
        try:
            # 絶対パスを取得
            abs_path = os.path.abspath(HTML_REPORT_FILE)
            file_url = f'file://{abs_path}'
            
            # ブラウザで開く
            webbrowser.open(file_url)
            print(f"✓ ブラウザで '{HTML_REPORT_FILE}' を開きました。")
        except Exception as e:
            print(f"エラー: ブラウザを開けませんでした。{e}")
            print(f"手動で開いてください: {os.path.abspath(HTML_REPORT_FILE)}")


def initialize_sample_data() -> None:
    """サンプルデータで members.csv を初期化"""
    if os.path.exists(MEMBERS_FILE):
        print(f"'{MEMBERS_FILE}' は既に存在します。")
        return
    
    sample_members = [
        (1, '田中太郎'),
        (2, '佐藤花子'),
        (3, '鈴木次郎'),
        (4, '高橋美咲'),
        (5, '伊藤健太'),
    ]
    
    try:
        with open(MEMBERS_FILE, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['ID', '名前'])
            for member_id, member_name in sample_members:
                writer.writerow([member_id, member_name])
        
        print(f"サンプルデータを '{MEMBERS_FILE}' に作成しました。")
        print("次のメンバーが登録されています:")
        for member_id, member_name in sample_members:
            print(f"  ID {member_id}: {member_name}")
    except Exception as e:
        print(f"エラー: {e}")


def main():
    """メイン関数"""
    import sys
    
    # コマンドライン引数の処理
    if len(sys.argv) > 1:
        if sys.argv[1] == '--init':
            initialize_sample_data()
            return
    
    # システムの初期化
    system = AttendanceSystem()
    
    # メンバーが登録されていない場合
    if not system.members:
        print("警告: メンバーが登録されていません。")
        print("以下のコマンドで初期化してください:")
        print("  python attendance_system.py --init")
        print()
        response = input("サンプルデータで初期化しますか？ (y/n): ").strip().lower()
        if response == 'y':
            initialize_sample_data()
            system = AttendanceSystem()
        else:
            print("メンバーを手動で追加してください。")
    
    # 対話型モードを実行
    system.run_interactive()


if __name__ == '__main__':
    main()
