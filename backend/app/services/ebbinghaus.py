from datetime import datetime, timedelta
from config import Config


class EbbinghausService:
    """艾宾浩斯遗忘曲线复习服务"""
    
    @staticmethod
    def get_next_review_date(current_stage, base_date=None):
        """
        根据当前复习阶段，计算下次复习日期
        
        Args:
            current_stage: 当前复习阶段 (0-5)
            base_date: 基准日期，默认为当前时间
        
        Returns:
            下次复习日期
        """
        if base_date is None:
            base_date = datetime.utcnow()
        
        intervals = Config.EBBINGHAUS_INTERVALS
        
        if current_stage >= len(intervals):
            # 超过最大阶段，标记为已掌握
            return None
        
        days = intervals[current_stage]
        next_date = base_date + timedelta(days=days)
        
        return next_date
    
    @staticmethod
    def calculate_review_stage(review_count, correct_count, wrong_count):
        """
        根据复习记录计算当前复习阶段
        
        Args:
            review_count: 总复习次数
            correct_count: 正确次数
            wrong_count: 错误次数
        
        Returns:
            复习阶段 (0-5)
        """
        if review_count == 0:
            return 0
        
        # 计算正确率
        accuracy = correct_count / review_count if review_count > 0 else 0
        
        # 如果正确率低于60%，降低阶段
        if accuracy < 0.6 and wrong_count > 0:
            return max(0, review_count - 1)
        
        # 否则按照正常流程增加阶段
        return min(review_count, len(Config.EBBINGHAUS_INTERVALS) - 1)
    
    @staticmethod
    def calculate_mastery_level(correct_count, wrong_count, review_count):
        """
        计算掌握程度 (1-5)
        
        Args:
            correct_count: 正确次数
            wrong_count: 错误次数
            review_count: 总复习次数
        
        Returns:
            掌握程度 (1-5)
        """
        if review_count == 0:
            return 0
        
        accuracy = correct_count / review_count
        
        if accuracy >= 0.95 and review_count >= 5:
            return 5  # 完全掌握
        elif accuracy >= 0.85 and review_count >= 4:
            return 4  # 熟练
        elif accuracy >= 0.70 and review_count >= 3:
            return 3  # 一般掌握
        elif accuracy >= 0.50 and review_count >= 2:
            return 2  # 初步掌握
        else:
            return 1  # 不熟悉
    
    @staticmethod
    def should_mark_as_mastered(mastery_level, review_stage):
        """
        判断是否应该标记为已掌握
        
        Args:
            mastery_level: 掌握程度
            review_stage: 复习阶段
        
        Returns:
            是否已掌握
        """
        # 掌握程度达到4以上，且完成了至少4个复习阶段
        return mastery_level >= 4 and review_stage >= 4

