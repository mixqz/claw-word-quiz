# -*- coding: utf-8 -*-
"""Phase C-1: c1_content.py 에서 ko-vocab.js · ko-read.js · ko-diag.js 를 만든다.

실행: python3 mini-apps/clay-word-quiz-tools/build_ko_data_c1.py
"""
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c1_content as C

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')


def js_json(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'))


def main():
    C.validate_all()
    items = C.build_vocab_items()
    from collections import Counter
    rel = Counter(x['rel'] for x in items)
    lv = Counter(x['level'] for x in items)
    vocab = {
        "version": "c1",
        "counts": {"total": len(items), "antonym": rel['antonym'], "synonym": rel['synonym'],
                   "category": rel['category'],
                   "member": sum(1 for x in items if x.get('kind') == 'member'),
                   "group": sum(1 for x in items if x.get('kind') == 'group')},
        "levels": {"easy": "쉬움", "medium": "보통", "hard": "어려움"},
        "relNames": {"antonym": "반의어", "synonym": "유의어", "category": "포함·분류"},
        "items": items,
    }
    header = ("/* 말랑 낱말 퀴즈 Phase C-1 — 국어 어휘 관계 300문항 (반의어 120 · 유의어 90 · 포함·분류 90)\n"
              "   원본: mini-apps/clay-word-quiz-tools/c1_content.py — 직접 고치지 말고 원장을 고쳐 다시 빌드한다.\n"
              "   모든 문항은 뜻·문맥을 함께 보여 준다(ㅐ/ㅔ 소리만으로 구분하는 문항 없음). */\n")
    out = header + 'window.CWQ_KO_VOCAB = ' + js_json(vocab) + ';\n'
    io.open(os.path.join(APP, 'ko-vocab.js'), 'w', encoding='utf-8').write(out)
    print('ko-vocab.js', len(out.encode('utf-8')), 'bytes', dict(rel), dict(lv))

    pl = Counter(p['level'] for p in C.PASSAGES)
    read = {
        "version": "c1",
        "counts": {"total": len(C.PASSAGES), "L1": pl['L1'], "L2": pl['L2'], "L3": pl['L3']},
        "levels": {
            "L1": {"name": "쉬움", "sub": "2~3문장 · 짧은 글"},
            "L2": {"name": "보통", "sub": "3문장 · 조금 긴 글"},
            "L3": {"name": "어려움", "sub": "3~4문장 · 생각하며 읽기"},
        },
        "passages": C.PASSAGES,
    }
    header2 = ("/* 말랑 낱말 퀴즈 Phase C-1 — 짧은 글 읽기 유창성 40편 (L1 쉬움 15 · L2 보통 15 · L3 어려움 10)\n"
               "   각 글: 제목 · 2~4문장 · '읽었어요!' 확인 · 3지선다 확인 문제 1개 + 해설. */\n")
    out2 = header2 + 'window.CWQ_KO_READ = ' + js_json(read) + ';\n'
    io.open(os.path.join(APP, 'ko-read.js'), 'w', encoding='utf-8').write(out2)
    print('ko-read.js', len(out2.encode('utf-8')), 'bytes', dict(pl))

    diag = {
        "version": "c1",
        "counts": {"total": len(C.DIAG)},
        "bands": [
            {"id": "st1", "band": "쉬움", "label": "쉬움 · 만5~6세", "sub": "그림·낱말 놀이부터 천천히"},
            {"id": "st2", "band": "보통", "label": "보통 · 초1", "sub": "맞춤법 낱말과 짧은 문장"},
            {"id": "st3", "band": "어려움", "label": "어려움 · 초2~3", "sub": "어휘 관계와 긴 글 읽기"},
        ],
        "recommend": {"0-4": "st1", "5-8": "st2", "9-12": "st3"},
        "items": C.DIAG,
    }
    header3 = ("/* 말랑 낱말 퀴즈 Phase C-1 — 국어 배치 진단 12문항 (맞춤법 4 · 어휘 4 · 읽기/받아쓰기 4)\n"
               "   추천만 한다 — 어떤 모드도 잠그지 않는다. */\n")
    out3 = header3 + 'window.CWQ_KO_DIAG = ' + js_json(diag) + ';\n'
    io.open(os.path.join(APP, 'ko-diag.js'), 'w', encoding='utf-8').write(out3)
    print('ko-diag.js', len(out3.encode('utf-8')), 'bytes', len(C.DIAG))


if __name__ == '__main__':
    main()
