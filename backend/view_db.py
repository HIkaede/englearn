"""
数据库查看工具 - 无需安装SQLite3
"""
import sqlite3
import sys
import os

# 数据库路径
DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'database', 'englearn.db')


def check_db_exists():
    """检查数据库是否存在"""
    if not os.path.exists(DB_PATH):
        print(f"❌ 数据库文件不存在: {DB_PATH}")
        print("\n请先启动后端服务创建数据库：")
        print("  cd backend")
        print("  python run.py")
        return False
    return True


def show_stats():
    """显示数据库统计信息"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print("📊 数据库统计信息")
    print("="*60)
    
    # 单词数量
    cursor.execute("SELECT COUNT(*) FROM words")
    word_count = cursor.fetchone()[0]
    print(f"\n📚 单词总数: {word_count}")
    
    # 用户数量
    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]
    print(f"👥 用户总数: {user_count}")
    
    # 学习记录
    cursor.execute("SELECT COUNT(*) FROM learning_records")
    learning_count = cursor.fetchone()[0]
    print(f"📖 学习记录: {learning_count}")
    
    # 打卡记录
    cursor.execute("SELECT COUNT(*) FROM checkins")
    checkin_count = cursor.fetchone()[0]
    print(f"✅ 打卡记录: {checkin_count}")
    
    # 论坛帖子
    cursor.execute("SELECT COUNT(*) FROM posts")
    post_count = cursor.fetchone()[0]
    print(f"💬 论坛帖子: {post_count}")
    
    conn.close()


def show_words(limit=10):
    """显示最近的单词"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print(f"\n" + "="*60)
    print(f"📝 最近添加的 {limit} 个单词")
    print("="*60)
    
    cursor.execute(f"""
        SELECT word, part_of_speech, definition, difficulty 
        FROM words 
        ORDER BY id DESC 
        LIMIT {limit}
    """)
    
    words = cursor.fetchall()
    
    if not words:
        print("\n❌ 还没有单词数据")
        print("\n导入单词：")
        print("  python import_words.py csv words_basic.csv")
    else:
        print(f"\n{'单词':<15} {'词性':<8} {'释义':<30} {'难度':<5}")
        print("-"*60)
        for word, pos, definition, difficulty in words:
            pos = pos or ''
            definition = (definition[:27] + '...') if len(definition) > 30 else definition
            print(f"{word:<15} {pos:<8} {definition:<30} {difficulty:<5}")
    
    conn.close()


def show_users():
    """显示用户信息"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print("👥 注册用户")
    print("="*60)
    
    cursor.execute("""
        SELECT username, email, total_words_learned, continuous_days, created_at
        FROM users
        ORDER BY id DESC
    """)
    
    users = cursor.fetchall()
    
    if not users:
        print("\n还没有注册用户")
    else:
        print(f"\n{'用户名':<15} {'邮箱':<25} {'已学单词':<10} {'连续打卡':<10}")
        print("-"*60)
        for username, email, learned, days, created in users:
            print(f"{username:<15} {email:<25} {learned:<10} {days}天")
    
    conn.close()


def execute_sql():
    """执行自定义SQL"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print("💻 SQL 查询工具")
    print("="*60)
    print("\n输入 SQL 语句（输入 'exit' 退出）:")
    print("示例: SELECT * FROM words LIMIT 5;\n")
    
    while True:
        try:
            sql = input("SQL> ").strip()
            
            if sql.lower() in ('exit', 'quit', 'q'):
                break
            
            if not sql:
                continue
            
            cursor.execute(sql)
            
            if sql.lower().startswith('select'):
                results = cursor.fetchall()
                if results:
                    # 显示列名
                    columns = [description[0] for description in cursor.description]
                    print("\n" + " | ".join(columns))
                    print("-" * 60)
                    
                    # 显示数据
                    for row in results:
                        print(" | ".join(str(x) for x in row))
                    print(f"\n共 {len(results)} 条记录")
                else:
                    print("查询结果为空")
            else:
                conn.commit()
                print(f"✅ 执行成功，影响 {cursor.rowcount} 行")
            
            print()
            
        except sqlite3.Error as e:
            print(f"❌ SQL错误: {e}\n")
        except KeyboardInterrupt:
            print("\n\n已退出")
            break
    
    conn.close()


def show_tables():
    """显示所有表"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print("📋 数据库表")
    print("="*60)
    
    cursor.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table' 
        ORDER BY name
    """)
    
    tables = cursor.fetchall()
    
    print("\n表名:")
    for table in tables:
        # 获取表的行数
        cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
        count = cursor.fetchone()[0]
        print(f"  • {table[0]:<30} ({count} 条记录)")
    
    conn.close()


def show_menu():
    """显示菜单"""
    print("\n" + "="*60)
    print("🗄️  EngLearn 数据库查看工具")
    print("="*60)
    print("\n请选择操作:")
    print("  1. 查看统计信息")
    print("  2. 查看最近的单词")
    print("  3. 查看用户列表")
    print("  4. 查看所有表")
    print("  5. 执行自定义SQL")
    print("  0. 退出")
    print("\n" + "="*60)


def main():
    """主函数"""
    if not check_db_exists():
        return
    
    while True:
        show_menu()
        choice = input("\n请输入选项 (0-5): ").strip()
        
        if choice == '1':
            show_stats()
        elif choice == '2':
            limit = input("显示多少个单词? (默认10): ").strip()
            limit = int(limit) if limit.isdigit() else 10
            show_words(limit)
        elif choice == '3':
            show_users()
        elif choice == '4':
            show_tables()
        elif choice == '5':
            execute_sql()
        elif choice == '0':
            print("\n再见！👋")
            break
        else:
            print("\n❌ 无效选项，请重新选择")
        
        input("\n按回车键继续...")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n已退出")
    except Exception as e:
        print(f"\n❌ 错误: {e}")

