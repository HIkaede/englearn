"""
单词导入工具
支持从CSV、JSON、Excel文件导入单词到数据库
"""
import csv
import json
import sys
from app import create_app, db
from app.models.word import Word, WordExample


def import_from_csv(file_path):
    """
    从CSV文件导入单词
    
    CSV格式要求：
    word,pronunciation_us,pronunciation_uk,part_of_speech,definition,difficulty,example_en,example_cn
    
    示例：
    abandon,əˈbændən,əˈbændən,v.,放弃；抛弃,4,"The crew abandoned the ship.","船员们放弃了船。"
    """
    app = create_app()
    with app.app_context():
        success_count = 0
        error_count = 0
        
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            for row in reader:
                try:
                    # 检查单词是否已存在
                    existing_word = Word.query.filter_by(word=row['word'].strip().lower()).first()
                    if existing_word:
                        print(f"⚠️  单词 '{row['word']}' 已存在，跳过")
                        continue
                    
                    # 创建单词
                    word = Word(
                        word=row['word'].strip().lower(),
                        pronunciation_us=row.get('pronunciation_us', '').strip(),
                        pronunciation_uk=row.get('pronunciation_uk', '').strip(),
                        part_of_speech=row.get('part_of_speech', '').strip(),
                        definition=row['definition'].strip(),
                        difficulty=int(row.get('difficulty', 5))
                    )
                    
                    db.session.add(word)
                    db.session.flush()  # 获取word的id
                    
                    # 添加例句（如果有）
                    if row.get('example_en') and row.get('example_cn'):
                        example = WordExample(
                            word_id=word.id,
                            sentence_en=row['example_en'].strip(),
                            sentence_cn=row['example_cn'].strip(),
                            source=row.get('source', 'Imported')
                        )
                        db.session.add(example)
                    
                    db.session.commit()
                    success_count += 1
                    print(f"✅ 成功导入: {word.word}")
                    
                except Exception as e:
                    db.session.rollback()
                    error_count += 1
                    print(f"❌ 导入失败: {row.get('word', 'Unknown')} - 错误: {str(e)}")
        
        print(f"\n导入完成！")
        print(f"成功: {success_count} 个")
        print(f"失败: {error_count} 个")


def import_from_json(file_path):
    """
    从JSON文件导入单词
    
    JSON格式要求：
    [
        {
            "word": "abandon",
            "pronunciation_us": "əˈbændən",
            "pronunciation_uk": "əˈbændən",
            "part_of_speech": "v.",
            "definition": "放弃；抛弃",
            "difficulty": 4,
            "examples": [
                {
                    "sentence_en": "The crew abandoned the ship.",
                    "sentence_cn": "船员们放弃了船。"
                }
            ]
        }
    ]
    """
    app = create_app()
    with app.app_context():
        success_count = 0
        error_count = 0
        
        with open(file_path, 'r', encoding='utf-8') as f:
            words_data = json.load(f)
        
        for word_data in words_data:
            try:
                # 检查单词是否已存在
                existing_word = Word.query.filter_by(word=word_data['word'].strip().lower()).first()
                if existing_word:
                    print(f"⚠️  单词 '{word_data['word']}' 已存在，跳过")
                    continue
                
                # 提取例句数据
                examples = word_data.pop('examples', [])
                
                # 创建单词
                word = Word(
                    word=word_data['word'].strip().lower(),
                    pronunciation_us=word_data.get('pronunciation_us', ''),
                    pronunciation_uk=word_data.get('pronunciation_uk', ''),
                    part_of_speech=word_data.get('part_of_speech', ''),
                    definition=word_data['definition'],
                    difficulty=word_data.get('difficulty', 5),
                    frequency=word_data.get('frequency', 0)
                )
                
                db.session.add(word)
                db.session.flush()
                
                # 添加例句
                for example_data in examples:
                    example = WordExample(
                        word_id=word.id,
                        sentence_en=example_data['sentence_en'],
                        sentence_cn=example_data['sentence_cn'],
                        source=example_data.get('source', 'Imported')
                    )
                    db.session.add(example)
                
                db.session.commit()
                success_count += 1
                print(f"✅ 成功导入: {word.word}")
                
            except Exception as e:
                db.session.rollback()
                error_count += 1
                print(f"❌ 导入失败: {word_data.get('word', 'Unknown')} - 错误: {str(e)}")
        
        print(f"\n导入完成！")
        print(f"成功: {success_count} 个")
        print(f"失败: {error_count} 个")


def create_sample_csv():
    """创建示例CSV文件"""
    sample_data = [
        ['word', 'pronunciation_us', 'pronunciation_uk', 'part_of_speech', 'definition', 'difficulty', 'example_en', 'example_cn', 'source'],
        ['abandon', 'əˈbændən', 'əˈbændən', 'v.', '放弃；抛弃；离弃', '4', 'The crew abandoned the sinking ship.', '船员们放弃了正在下沉的船。', 'Example'],
        ['ability', 'əˈbɪləti', 'əˈbɪləti', 'n.', '能力；才能', '3', 'She has the ability to speak five languages.', '她有能力说五种语言。', 'Example'],
        ['achieve', 'əˈtʃiːv', 'əˈtʃiːv', 'v.', '实现；取得；完成', '4', 'Work hard and you will achieve your goals.', '努力工作，你就会实现目标。', 'Example'],
    ]
    
    with open('sample_words.csv', 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerows(sample_data)
    
    print("✅ 已创建示例文件: sample_words.csv")


def create_sample_json():
    """创建示例JSON文件"""
    sample_data = [
        {
            "word": "abandon",
            "pronunciation_us": "əˈbændən",
            "pronunciation_uk": "əˈbændən",
            "part_of_speech": "v.",
            "definition": "放弃；抛弃；离弃",
            "difficulty": 4,
            "examples": [
                {
                    "sentence_en": "The crew abandoned the sinking ship.",
                    "sentence_cn": "船员们放弃了正在下沉的船。",
                    "source": "Example"
                }
            ]
        },
        {
            "word": "ability",
            "pronunciation_us": "əˈbɪləti",
            "pronunciation_uk": "əˈbɪləti",
            "part_of_speech": "n.",
            "definition": "能力；才能",
            "difficulty": 3,
            "examples": [
                {
                    "sentence_en": "She has the ability to speak five languages.",
                    "sentence_cn": "她有能力说五种语言。",
                    "source": "Example"
                }
            ]
        }
    ]
    
    with open('sample_words.json', 'w', encoding='utf-8') as f:
        json.dump(sample_data, f, ensure_ascii=False, indent=2)
    
    print("✅ 已创建示例文件: sample_words.json")


def show_usage():
    """显示使用说明"""
    print("""
╔════════════════════════════════════════════════════════════════╗
║                      单词导入工具                              ║
╚════════════════════════════════════════════════════════════════╝

使用方法：

1. 从CSV文件导入：
   python import_words.py csv your_words.csv

2. 从JSON文件导入：
   python import_words.py json your_words.json

3. 创建示例CSV文件：
   python import_words.py create-csv

4. 创建示例JSON文件：
   python import_words.py create-json

CSV 格式要求：
  word,pronunciation_us,pronunciation_uk,part_of_speech,definition,difficulty,example_en,example_cn

JSON 格式要求：
  [
    {
      "word": "abandon",
      "pronunciation_us": "əˈbændən",
      "definition": "放弃",
      "difficulty": 4,
      "examples": [...]
    }
  ]

字段说明：
  - word: 单词（必填）
  - pronunciation_us: 美式发音（可选）
  - pronunciation_uk: 英式发音（可选）
  - part_of_speech: 词性，如 n./v./adj.（可选）
  - definition: 中文释义（必填）
  - difficulty: 难度等级 1-10（可选，默认5）
  - example_en: 英文例句（可选）
  - example_cn: 中文例句（可选）

注意事项：
  - 文件必须使用 UTF-8 编码
  - 已存在的单词会被跳过
  - 导入前请先启动后端服务（python run.py）以初始化数据库
    """)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        show_usage()
        sys.exit(0)
    
    command = sys.argv[1]
    
    if command == 'csv':
        if len(sys.argv) < 3:
            print("❌ 错误：请提供CSV文件路径")
            print("示例：python import_words.py csv words.csv")
            sys.exit(1)
        import_from_csv(sys.argv[2])
    
    elif command == 'json':
        if len(sys.argv) < 3:
            print("❌ 错误：请提供JSON文件路径")
            print("示例：python import_words.py json words.json")
            sys.exit(1)
        import_from_json(sys.argv[2])
    
    elif command == 'create-csv':
        create_sample_csv()
    
    elif command == 'create-json':
        create_sample_json()
    
    else:
        print(f"❌ 未知命令: {command}")
        show_usage()
        sys.exit(1)

