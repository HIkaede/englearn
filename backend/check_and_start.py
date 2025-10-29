"""
启动前检查脚本 - 确保所有条件满足
"""
import os
import sys
import sqlite3

def check_venv():
    """检查虚拟环境"""
    print("1️⃣ 检查虚拟环境...")
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("   ❌ 虚拟环境未激活")
        print("   请先运行: venv\\Scripts\\activate")
        return False
    print("   ✅ 虚拟环境已激活")
    return True

def check_dependencies():
    """检查依赖"""
    print("\n2️⃣ 检查依赖包...")
    try:
        import flask
        import flask_sqlalchemy
        import flask_cors
        import flask_jwt_extended
        print("   ✅ 所有依赖已安装")
        return True
    except ImportError as e:
        print(f"   ❌ 缺少依赖: {e}")
        print("   请运行: pip install -r requirements.txt")
        return False

def check_database():
    """检查数据库"""
    print("\n3️⃣ 检查数据库...")
    db_path = os.path.join(os.path.dirname(__file__), '..', 'database', 'englearn.db')
    
    if not os.path.exists(db_path):
        print("   ⚠️  数据库文件不存在（首次启动会自动创建）")
        return True
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 检查单词数量
        cursor.execute("SELECT COUNT(*) FROM words")
        word_count = cursor.fetchone()[0]
        
        # 检查用户数量
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        
        conn.close()
        
        print(f"   ✅ 数据库存在")
        print(f"      📚 单词数量: {word_count}")
        print(f"      👥 用户数量: {user_count}")
        
        if word_count == 0:
            print("\n   ⚠️  警告：数据库中没有单词！")
            print("   建议导入单词数据：")
            print("      python import_words.py csv words_basic.csv")
            return True
        
        return True
        
    except Exception as e:
        print(f"   ❌ 数据库错误: {e}")
        return False

def check_port():
    """检查端口"""
    print("\n4️⃣ 检查端口占用...")
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('127.0.0.1', 5000))
    sock.close()
    
    if result == 0:
        print("   ⚠️  端口 5000 已被占用")
        print("   如果后端已在运行，请忽略此警告")
        print("   否则请结束占用进程：")
        print("      netstat -ano | findstr :5000")
        print("      taskkill /F /PID <进程ID>")
        return True
    else:
        print("   ✅ 端口 5000 可用")
        return True

def show_start_guide():
    """显示启动指南"""
    print("\n" + "="*60)
    print("🚀 启动指南")
    print("="*60)
    print("\n终端1 - 后端服务:")
    print("   cd backend")
    print("   venv\\Scripts\\activate")
    print("   python run.py")
    print("\n终端2 - 前端应用:")
    print("   cd frontend")
    print("   npm run serve")
    print("\n然后访问: http://localhost:8080")
    print("="*60)

def main():
    print("\n" + "="*60)
    print("🔍 EngLearn 启动前检查")
    print("="*60 + "\n")
    
    checks = [
        # check_venv(),  # 虚拟环境检查可能在某些情况下不准确，暂时注释
        check_dependencies(),
        check_database(),
        check_port()
    ]
    
    print("\n" + "="*60)
    if all(checks):
        print("✅ 所有检查通过！可以启动应用")
        show_start_guide()
    else:
        print("❌ 部分检查未通过，请先解决上述问题")
    print("="*60 + "\n")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n已取消")
    except Exception as e:
        print(f"\n❌ 错误: {e}")

