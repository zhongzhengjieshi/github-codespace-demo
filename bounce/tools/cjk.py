"""Chinese (CJK) support for the town story engine.

- tokens(text): the engine's word list. Chinese runs are segmented into 2-4 char
  words (so a plan.json "at": "w7" mark and a caption land on a real word);
  runs of latin letters/digits stay one token, like English words.
- is_cjk(text): does the text need the Chinese voice / fonts?

plan_story, the voice tools and the caption renderer all use tokens(), so a "wN"
mark in plan.json always means the same word in the narration.
"""
import re

CJK = re.compile(r"[\u2e80-\u2eff\u3000-\u303f\u31c0-\u31ef\u3200-\u32ff"
                 r"\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\ufe30-\ufe4f\uff00-\uffef]")

# tiny Chinese segmenter for this style's vocabulary: the big words (2-4 chars)
# get their own token; everything else falls into 1-2 char tokens
SEG2 = ("因为", "所以", "但是", "然后", "接着", "突然", "结果", "居然", "竟然", "原来", "最后", "只见",
        "这时", "那边", "这里", "知道", "以为", "开始", "杯子", "酒杯", "老板", "数到", "碰倒", "整桌",
        "喝完", "碰杯", "啤酒", "扎啤", "小镇", "规矩", "笑声", "桌子", "旁边", "让座", "打嗝", "比谁",
        "谁先", "先笑", "请客", "下一轮", "再坐", "坐下", "站起来", "倒了", "全桌", "全部", "笑出声",
        "最大声", "最响", "谁最", "就请", "请下一轮", "免单", "扑克脸", "喷上天", "数到三", "绷住", "笑趴")
SEG1 = ("这", "那", "了", "的", "是", "我", "你", "他", "她", "们", "在", "都", "就", "也", "不", "没",
        "会", "能", "要", "把", "给", "和", "与", "上", "下", "里", "中", "前", "后", "又", "还", "只",
        "一", "二", "三", "个", "杯", "桌", "声", "轮", "钱", "座", "嗝", "响", "笑", "喝", "碰", "让",
        "请", "说", "数", "到", "三", "先", "后", "全", "整", "最", "大", "小", "人", "谁", "什么",
        "怎么", "为什么", "没", "有", "着", "过", "吧", "吗", "呢", "啊", "哦", "嗯", "哈", "嘿")

_PUNCT_RE = re.compile(r"^[\s，。！？、；：“”‘’（）《》〈〉【】〔〕…—·～「」『』〖〗.,!?;:()\[\]{}<>~#$%&*+=/\\|@^_`\"'-]+$")


def is_cjk(text):
    return bool(CJK.search(text or ""))


def _is_punct(tok):
    return bool(tok) and bool(_PUNCT_RE.match(tok))


def _seg_cn(s):
    """-> tokens for a pure-Chinese run (longest match first, then 2-char, then 1-char)."""
    out, i = [], 0
    n = len(s)
    while i < n:
        if s[i:i + 3] in SEG2:
            out.append(s[i:i + 3]); i += 3; continue
        if s[i:i + 2] in SEG2:
            out.append(s[i:i + 2]); i += 2; continue
        if i + 1 < n and s[i:i + 2] not in SEG1 and s[i + 1:i + 2] not in SEG1:
            out.append(s[i:i + 2]); i += 2; continue
        out.append(s[i]); i += 1
    return out


def tokens(text):
    """-> word list: Chinese runs segmented (2-4 char words), latin/digit runs as one word.
    Pure punctuation tokens are dropped (they would only be noise as captions)."""
    out, buf, cn_run = [], "", ""
    for ch in text:
        if CJK.match(ch):
            if buf:
                out.append(buf); buf = ""
            cn_run += ch
        else:
            if cn_run:
                out += _seg_cn(cn_run); cn_run = ""
            buf += ch
    if cn_run:
        out += _seg_cn(cn_run)
    if buf:
        out.append(buf)
    words = []
    for w in out:
        w = w.strip()
        while w and _is_punct(w[-1:]):          # strip punctuation off the word's edges
            w = w[:-1].strip()
        while w and _is_punct(w[:1]):
            w = w[1:].strip()
        if w:
            words.append(w)
    return words
