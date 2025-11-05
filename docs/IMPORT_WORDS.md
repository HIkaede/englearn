# 单词导入指南

## 快速开始

在使用 Docker 部署的环境中，可以将自定义的 `words_*.csv` / `words_*.json` 文件放到项目根目录下的 `words/` 文件夹，然后执行：

```bash
sudo docker compose exec backend python import_words.py csv words/words_custom.csv
```

容器会将 `words/` 文件夹自动挂载到 `/app/words`，因此路径前缀始终为 `words/`。

### 方法一：使用导入工具（推荐）

#### 1. 创建示例文件

```bash
cd backend
# 激活虚拟环境后
python import_words.py create-csv
# 或
python import_words.py create-json
```

这会生成示例文件 `sample_words.csv` 或 `sample_words.json`

#### 2. 编辑文件，添加你的单词

**CSV 格式示例：**
```csv
word,pronunciation_us,pronunciation_uk,part_of_speech,definition,difficulty,example_en,example_cn,source
abandon,əˈbændən,əˈbændən,v.,放弃；抛弃,4,"The crew abandoned the ship.","船员们放弃了船。",Example
ability,əˈbɪləti,əˈbɪləti,n.,能力；才能,3,"She has great ability.","她很有才能。",Example
```

**JSON 格式示例：**
```json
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
```

#### 3. 导入到数据库

```bash
# 导入 CSV
python import_words.py csv your_words.csv

# 导入 JSON
python import_words.py json your_words.json
```

### 方法二：直接使用 SQLite 命令

#### 1. 找到数据库文件

数据库位置：`database/englearn.db`

#### 2. 使用 SQLite 命令行

```bash
# 进入数据库
sqlite3 database/englearn.db

# 查看现有单词
SELECT * FROM words;

# 插入单词
INSERT INTO words (word, pronunciation_us, part_of_speech, definition, difficulty) 
VALUES ('example', 'ɪɡˈzæmpl', 'n.', '例子；榜样', 3);

# 获取刚插入单词的ID
SELECT id FROM words WHERE word='example';

# 插入例句（假设上一步得到的ID是11）
INSERT INTO word_examples (word_id, sentence_en, sentence_cn) 
VALUES (11, 'This is an example.', '这是一个例子。');

# 退出
.quit
```

### 方法三：使用 Python 脚本批量导入

创建文件 `backend/my_import.py`：

```python
from app import create_app, db
from app.models.word import Word, WordExample

# 你的单词数据
my_words = [
    {
        'word': 'example',
        'pronunciation_us': 'ɪɡˈzæmpl',
        'part_of_speech': 'n.',
        'definition': '例子；榜样',
        'difficulty': 3,
        'examples': [
            {
                'sentence_en': 'This is an example.',
                'sentence_cn': '这是一个例子。'
            }
        ]
    },
    # 添加更多单词...
]

app = create_app()
with app.app_context():
    for word_data in my_words:
        # 检查是否已存在
        if Word.query.filter_by(word=word_data['word']).first():
            print(f"单词 {word_data['word']} 已存在")
            continue
        
        # 提取例句
        examples = word_data.pop('examples', [])
        
        # 创建单词
        word = Word(**word_data)
        db.session.add(word)
        db.session.flush()
        
        # 添加例句
        for ex in examples:
            example = WordExample(
                word_id=word.id,
                sentence_en=ex['sentence_en'],
                sentence_cn=ex['sentence_cn']
            )
            db.session.add(example)
        
        db.session.commit()
        print(f"✅ 导入成功: {word.word}")

print("导入完成！")
```

运行：
```bash
python my_import.py
```

## 字段说明

### words 表字段

| 字段 | 类型 | 必填 | 说明 | 示例 |
|------|------|------|------|------|
| word | String | ✅ 是 | 单词（小写） | "abandon" |
| pronunciation_us | String | ❌ 否 | 美式音标 | "əˈbændən" |
| pronunciation_uk | String | ❌ 否 | 英式音标 | "əˈbændən" |
| part_of_speech | String | ❌ 否 | 词性 | "v." / "n." / "adj." |
| definition | String | ✅ 是 | 中文释义 | "放弃；抛弃" |
| difficulty | Integer | ❌ 否 | 难度(1-10) | 4 |
| audio_url_us | String | ❌ 否 | 美式发音URL | "" |
| audio_url_uk | String | ❌ 否 | 英式发音URL | "" |
| frequency | Integer | ❌ 否 | 词频 | 0 |

### word_examples 表字段

| 字段 | 类型 | 必填 | 说明 | 示例 |
|------|------|------|------|------|
| word_id | Integer | ✅ 是 | 关联的单词ID | 1 |
| sentence_en | String | ✅ 是 | 英文例句 | "This is an example." |
| sentence_cn | String | ✅ 是 | 中文翻译 | "这是一个例子。" |
| source | String | ❌ 否 | 来源 | "News" |
| source_url | String | ❌ 否 | 来源链接 | "" |

## 批量导入示例

### 准备1000个单词的CSV文件

```csv
word,pronunciation_us,part_of_speech,definition,difficulty,example_en,example_cn
abandon,əˈbændən,v.,放弃,4,"Don't abandon hope.","不要放弃希望。"
ability,əˈbɪləti,n.,能力,3,"He has great ability.","他很有才能。"
...（继续添加更多单词）
```

### 使用Excel准备数据

1. 在Excel中创建表格，列名如上
2. 填入单词数据
3. 另存为CSV格式（UTF-8编码）
4. 使用导入工具导入：`python import_words.py csv words.csv`

## 在线单词库资源

可以从以下来源获取单词数据：

1. **词库网站**
   - 柯林斯词典
   - 牛津词典
   - 有道词典

2. **开源单词库**
   - ECDICT（https://github.com/skywind3000/ECDICT）
   - 简明英汉词典

3. **考试单词表**
   - CET-4/6单词表
   - 托福/雅思词汇
   - GRE词汇

## 数据验证

导入后验证数据：

```bash
sqlite3 database/englearn.db

-- 查看总单词数
SELECT COUNT(*) FROM words;

-- 查看最近导入的10个单词
SELECT word, definition FROM words ORDER BY id DESC LIMIT 10;

-- 查看有例句的单词
SELECT w.word, COUNT(e.id) as example_count 
FROM words w 
LEFT JOIN word_examples e ON w.id = e.word_id 
GROUP BY w.id 
HAVING example_count > 0;
```

## 常见问题

### Q: 如何避免重复导入？
A: 导入工具会自动检查，已存在的单词会被跳过。

### Q: 导入大量单词时很慢怎么办？
A: 可以关闭自动提交，批量导入后统一提交：
```python
for word_data in words:
    # 添加单词...
    db.session.add(word)
    
    # 每100个提交一次
    if len(words) % 100 == 0:
        db.session.commit()

db.session.commit()  # 最后提交剩余的
```

### Q: 如何更新已存在的单词？
A: 使用Python脚本：
```python
word = Word.query.filter_by(word='abandon').first()
if word:
    word.definition = '新的释义'
    db.session.commit()
```

### Q: 如何导出单词数据？
A: 使用SQLite命令：
```bash
sqlite3 database/englearn.db
.headers on
.mode csv
.output words_export.csv
SELECT * FROM words;
.quit
```

### Q: 支持从Excel直接导入吗？
A: 将Excel另存为CSV格式（UTF-8编码）后使用导入工具。

## 提示

1. **编码问题**：确保文件使用 UTF-8 编码保存
2. **数据质量**：导入前检查数据格式是否正确
3. **备份数据**：导入前备份数据库文件
4. **测试导入**：先用少量数据测试，确认无误后再批量导入
5. **例句质量**：提供真实、实用的例句能提高学习效果

## 推荐工作流

1. **准备数据** → 在Excel中整理单词
2. **导出CSV** → 另存为UTF-8编码的CSV
3. **测试导入** → 先导入10-20个单词测试
4. **查看效果** → 在Web界面查看导入的单词
5. **批量导入** → 确认无误后导入全部数据
6. **验证数据** → 检查导入的数量和质量

祝你成功导入单词数据！📚

