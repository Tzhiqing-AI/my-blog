"""搜索词高亮：把 query 中出现的词在文本里包上 <mark>。

英文词按单词边界匹配，中文词按子串匹配（中文分词边界不可靠，子串最稳）。
单次正则替换，替换结果不会被二次扫描，不会误伤注入的 <mark> 标签。
"""
import re


def highlight_text(text, query=''):
    if not query or not text:
        return text or ''
    alts = []
    for token in query.split():
        if not token:
            continue
        if re.search(r'[\u4e00-\u9fff]', token):
            alts.append(re.escape(token))
        else:
            alts.append(r'(?<![A-Za-z0-9_])' + re.escape(token) + r'(?![A-Za-z0-9_])')
    if not alts:
        return text
    # 长的优先，避免短词先命中造成嵌套
    pattern = re.compile('|'.join(sorted(set(alts), key=len, reverse=True)), re.IGNORECASE)
    return pattern.sub(lambda m: f'<mark>{m.group(0)}</mark>', text)
