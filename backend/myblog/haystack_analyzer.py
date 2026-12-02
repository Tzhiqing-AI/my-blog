"""
Whoosh 中英文混合分析器

Whoosh 默认的正则分词器把连续中文当作一个整体 token，导致中文只能整句精确匹配。
此分析器：
- 英文/数字：按词切分并转小写（保留完整单词）
- 中文：连续汉字切成 unigram + bigram，支持按字、按词（双字）子串搜索
"""
import re

from whoosh.analysis import RegexTokenizer, LowercaseFilter, Filter

CJK_RE = re.compile(r'[\u4e00-\u9fff]+')


class CJKNgramFilter(Filter):
    """把连续中文 token 展开为单字和相邻双字，其他 token 原样保留。"""

    def __call__(self, tokens):
        for token in tokens:
            text = token.text
            if CJK_RE.fullmatch(text) and len(text) >= 2:
                # 双字优先（词粒度），再补单字（字粒度）
                for size in (2, 1):
                    for i in range(len(text) - size + 1):
                        gram = token.copy()
                        gram.text = text[i:i + size]
                        gram.boost = 1.0
                        yield gram
            else:
                yield token


# 英文数字按词、连续汉字按段切分
cjk_analyzer = (
    RegexTokenizer(expression=r"[A-Za-z0-9_]+|[\u4e00-\u9fff]+")
    | LowercaseFilter()
    | CJKNgramFilter()
)
