# 单词数据导入说明

## 已准备的示例数据文件

我已经为您准备了三个不同难度级别的单词数据文件：

### 📚 文件列表

1. **words_basic.csv** - 基础单词（50个）
   - 难度：2-5
   - 适合：初学者、高中水平
   - 包含：常用基础词汇

2. **words_intermediate.csv** - 中级单词（50个）
   - 难度：3-5
   - 适合：大学四六级、中级学习者
   - 包含：常用进阶词汇

3. **words_advanced.json** - 高级单词（20个）
   - 难度：6-7
   - 适合：考研、托福雅思、高级学习者
   - 包含：学术词汇、专业词汇

**总计：120个精选单词，全部带音标、例句和翻译！**

## 🚀 快速导入

### Docker 环境快速导入

如果后端通过 `docker compose` 运行，只需把文件放到项目根目录的 `words/` 文件夹（容器内路径为 `/app/words`），然后执行：

```bash
sudo docker compose exec backend python import_words.py csv words/words_basic.csv
```

> JSON 格式同理，将命令中的 `csv` 换成 `json` 并指定文件名即可。

### 第一步：确保后端已启动

```bash
cd backend
# 激活虚拟环境
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 首次启动后端（会自动创建数据库）
python run.py
```

看到数据库初始化成功后，按 `Ctrl+C` 停止服务。

### 第二步：导入单词数据

#### 方法1：导入所有单词（推荐）

```bash
# 导入基础单词
python import_words.py csv words_basic.csv

# 导入中级单词
python import_words.py csv words_intermediate.csv

# 导入高级单词
python import_words.py json words_advanced.json
```

#### 方法2：只导入部分单词

```bash
# 只导入基础单词
python import_words.py csv words_basic.csv
```

### 第三步：验证导入结果

```bash
# 启动后端服务
python run.py

# 在另一个终端窗口，进入数据库查看
sqlite3 ../database/englearn.db

# 查看单词总数
SELECT COUNT(*) FROM words;

# 查看最近导入的10个单词
SELECT word, definition, difficulty FROM words ORDER BY id DESC LIMIT 10;

# 退出数据库
.quit
```

## 📊 导入结果预览

成功导入后，您应该看到类似的输出：

```
✅ 成功导入: abandon
✅ 成功导入: ability
✅ 成功导入: abroad
...
✅ 成功导入: consider

导入完成！
成功: 50 个
失败: 0 个
```

## 🎯 使用指南

### 1. 启动应用

```bash
# 启动后端
cd backend
python run.py

# 启动前端（新终端）
cd frontend
npm run serve
```

### 2. 注册登录

访问 http://localhost:8080
- 点击"立即注册"
- 填写信息并注册

### 3. 开始学习

- 进入"学习"页面
- 系统会展示导入的单词
- 查看单词、音标、释义和例句
- 完成学习后系统自动安排复习

## 📝 单词数据示例

### CSV 格式示例：
```csv
word,pronunciation_us,part_of_speech,definition,difficulty,example_en,example_cn
abandon,əˈbændən,v.,放弃；抛弃,4,"Don't abandon hope.","不要放弃希望。"
```

### JSON 格式示例：
```json
{
  "word": "extraordinary",
  "pronunciation_us": "ɪkˈstrɔːrdəneri",
  "part_of_speech": "adj.",
  "definition": "非凡的；特别的",
  "difficulty": 6,
  "examples": [
    {
      "sentence_en": "She has extraordinary talent.",
      "sentence_cn": "她有非凡的才能。"
    }
  ]
}
```

## 🔧 自定义单词

### 添加自己的单词

1. **复制现有文件**
```bash
cp words_basic.csv my_words.csv
```

2. **编辑文件**（用Excel或文本编辑器）
```csv
word,pronunciation_us,part_of_speech,definition,difficulty,example_en,example_cn
hello,həˈloʊ,interj.,你好,1,"Hello everyone!","大家好！"
world,wɜːrld,n.,世界,2,"Welcome to the world.","欢迎来到这个世界。"
```

3. **导入**
```bash
python import_words.py csv my_words.csv
```

## 📖 单词难度级别说明

- **1-2**: 最基础（小学-初中）
- **3-4**: 基础（高中-大学四级）
- **5**: 中级（大学六级）
- **6-7**: 高级（考研-托福雅思）
- **8-10**: 专业（GRE-学术）

## 💡 学习建议

1. **循序渐进**
   - 先导入基础单词
   - 掌握后再导入中级单词
   - 最后挑战高级单词

2. **合理安排**
   - 设置每日学习目标（建议10-20个）
   - 坚持每天复习
   - 利用PK功能巩固记忆

3. **持之以恒**
   - 每天打卡
   - 按时复习
   - 参与讨论区交流

## 🎓 扩展单词库

### 在线词库资源

1. **ECDICT** - 开源英汉词典
   - 网址：https://github.com/skywind3000/ECDICT
   - 包含：77万+词条

2. **CET词汇表**
   - CET-4：4500词
   - CET-6：6000词

3. **考研词汇**
   - 考研大纲：5500词

您可以从这些资源下载词汇，转换为CSV格式后导入。

## ❓ 常见问题

### Q: 导入时提示"单词已存在"？
A: 这是正常的，工具会自动跳过已存在的单词，防止重复。

### Q: 如何清空已导入的单词？
A: 删除数据库文件后重新启动：
```bash
rm ../database/englearn.db
python run.py  # 会重新创建数据库
```

### Q: 可以导入多少个单词？
A: 没有限制，SQLite可以轻松处理数万个单词。

### Q: 导入后在哪里看到单词？
A: 登录后进入"学习"页面，系统会从导入的单词中选取新词展示。

## 🎉 开始学习

现在您已经有了120个精选单词，可以：
1. 启动应用
2. 注册账号
3. 开始学习之旅

祝您学习愉快！📚✨

