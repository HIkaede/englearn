from app import db
from app.models.word import Word, WordExample


def init_sample_words():
    """初始化示例单词数据"""
    # 检查是否已有数据
    if Word.query.count() > 0:
        return
    
    sample_words = [
        {
            'word': 'abandon',
            'pronunciation_us': 'əˈbændən',
            'pronunciation_uk': 'əˈbændən',
            'part_of_speech': 'v.',
            'definition': '放弃；抛弃；离弃',
            'difficulty': 4,
            'examples': [
                {
                    'sentence_en': 'The crew abandoned the sinking ship.',
                    'sentence_cn': '船员们放弃了正在下沉的船。',
                    'source': 'News Article'
                }
            ]
        },
        {
            'word': 'ability',
            'pronunciation_us': 'əˈbɪləti',
            'pronunciation_uk': 'əˈbɪləti',
            'part_of_speech': 'n.',
            'definition': '能力；才能',
            'difficulty': 3,
            'examples': [
                {
                    'sentence_en': 'She has the ability to speak five languages.',
                    'sentence_cn': '她有能力说五种语言。',
                    'source': 'Example Sentence'
                }
            ]
        },
        {
            'word': 'abroad',
            'pronunciation_us': 'əˈbrɔːd',
            'pronunciation_uk': 'əˈbrɔːd',
            'part_of_speech': 'adv.',
            'definition': '在国外；到国外',
            'difficulty': 3,
            'examples': [
                {
                    'sentence_en': 'He studied abroad for two years.',
                    'sentence_cn': '他在国外学习了两年。',
                    'source': 'Example Sentence'
                }
            ]
        },
        {
            'word': 'achieve',
            'pronunciation_us': 'əˈtʃiːv',
            'pronunciation_uk': 'əˈtʃiːv',
            'part_of_speech': 'v.',
            'definition': '实现；取得；完成',
            'difficulty': 4,
            'examples': [
                {
                    'sentence_en': 'Work hard and you will achieve your goals.',
                    'sentence_cn': '努力工作，你就会实现目标。',
                    'source': 'Example Sentence'
                }
            ]
        },
        {
            'word': 'advantage',
            'pronunciation_us': 'ədˈvæntɪdʒ',
            'pronunciation_uk': 'ədˈvɑːntɪdʒ',
            'part_of_speech': 'n.',
            'definition': '优势；利益；有利条件',
            'difficulty': 4,
            'examples': [
                {
                    'sentence_en': 'Her experience gave her a big advantage.',
                    'sentence_cn': '她的经验给了她很大的优势。',
                    'source': 'Example Sentence'
                }
            ]
        },
        {
            'word': 'ancient',
            'pronunciation_us': 'ˈeɪnʃənt',
            'pronunciation_uk': 'ˈeɪnʃənt',
            'part_of_speech': 'adj.',
            'definition': '古代的；古老的',
            'difficulty': 3,
            'examples': [
                {
                    'sentence_en': 'The ancient city was discovered in 1950.',
                    'sentence_cn': '这座古城是1950年被发现的。',
                    'source': 'History Article'
                }
            ]
        },
        {
            'word': 'beautiful',
            'pronunciation_us': 'ˈbjuːtɪfl',
            'pronunciation_uk': 'ˈbjuːtɪfl',
            'part_of_speech': 'adj.',
            'definition': '美丽的；漂亮的',
            'difficulty': 2,
            'examples': [
                {
                    'sentence_en': 'What a beautiful day!',
                    'sentence_cn': '多么美好的一天！',
                    'source': 'Example Sentence'
                }
            ]
        },
        {
            'word': 'challenge',
            'pronunciation_us': 'ˈtʃælɪndʒ',
            'pronunciation_uk': 'ˈtʃælɪndʒ',
            'part_of_speech': 'n./v.',
            'definition': '挑战；质疑',
            'difficulty': 5,
            'examples': [
                {
                    'sentence_en': 'This job will be a real challenge.',
                    'sentence_cn': '这份工作将是一个真正的挑战。',
                    'source': 'Example Sentence'
                }
            ]
        },
        {
            'word': 'develop',
            'pronunciation_us': 'dɪˈveləp',
            'pronunciation_uk': 'dɪˈveləp',
            'part_of_speech': 'v.',
            'definition': '发展；开发；培养',
            'difficulty': 4,
            'examples': [
                {
                    'sentence_en': 'The company develops software for mobile phones.',
                    'sentence_cn': '该公司为手机开发软件。',
                    'source': 'Tech News'
                }
            ]
        },
        {
            'word': 'environment',
            'pronunciation_us': 'ɪnˈvaɪrənmənt',
            'pronunciation_uk': 'ɪnˈvaɪrənmənt',
            'part_of_speech': 'n.',
            'definition': '环境；周围状况',
            'difficulty': 5,
            'examples': [
                {
                    'sentence_en': 'We must protect the environment.',
                    'sentence_cn': '我们必须保护环境。',
                    'source': 'News Article'
                }
            ]
        }
    ]
    
    for word_data in sample_words:
        examples = word_data.pop('examples', [])
        
        word = Word(**word_data)
        db.session.add(word)
        db.session.flush()  # 获取word的id
        
        for example_data in examples:
            example = WordExample(word_id=word.id, **example_data)
            db.session.add(example)
    
    db.session.commit()
    print(f'Initialized {len(sample_words)} sample words.')

