# -*- coding: utf-8 -*-
"""Phase D: index.html 에 통합 부모 주간 리포트 · 다자녀 프로필 · JSON 백업/복원을 넣는다.

index_before_d.html 스냅숏(최초 1회)에서 시작해 매번 같은 결과를 만든다(멱등).
"""
import io
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
HTML = os.path.join(APP, 'index.html')
SNAP = os.path.join(TOOLS, 'index_before_d.html')
PRELUDE = os.path.join(TOOLS, 'd_phase_prelude.js')
BLOCK = os.path.join(TOOLS, 'd_phase_block.js')
CSS_FILE = os.path.join(TOOLS, 'd_phase.css')


def rep(html, old, new, n=1):
    c = html.count(old)
    assert c == n, 'expected %d got %d: %r' % (n, c, old[:120])
    return html.replace(old, new)


def transform(html, css, prelude, block):
    # ---------- CSS ----------
    html = rep(html, '\n</style>\n</head>', '\n' + css + '\n</style>\n</head>')

    # ---------- JS 1: 맨 위 저장소 라우팅 프렐루드 ----------
    html = rep(html,
               "(function(){\n  'use strict';\n",
               "(function(){\n  'use strict';\n\n" + prelude + "\n")

    # ---------- JS 2: Phase D 블록 (init 직전) ----------
    html = rep(html, '  function init(){\n', block + '\n  function init(){\n')

    # ---------- 기록 탭: 보호자 확인 + 주간 대시보드 + 프로필 + 백업 ----------
    html = rep(html,
               "      '<div class=\"page-head\"><h2 class=\"page-title\">기록</h2><span class=\"count-pill\">연속 ' + streak + '일</span></div>' +\n",
               "      '<div class=\"page-head\"><h2 class=\"page-title\">기록</h2><span class=\"count-pill\">연속 ' + streak + '일</span></div>' +\n"
               "      dParentToolsHtml() +\n")
    html = rep(html,
               '    if (MA) bindMaRecords(box);\n  }\n',
               '    if (MA) bindMaRecords(box);\n'
               '    dBindParentTools(box);\n'
               '  }\n')

    # ---------- 허브 머리말: 아이가 2명 이상일 때만 작은 아이 칩 ----------
    html = rep(html,
               "$('hub-greet').innerHTML =\n      '<div class=\"hub-head\">",
               "$('hub-greet').innerHTML =\n"
               "      '<div class=\"d-hub-top\" id=\"d-hub-top\">' + dHubChipHtml() + '</div>' +\n"
               "      '<div class=\"hub-head\">")
    html = rep(html,
               "    var bandBtns = $('hub-greet').querySelectorAll('[data-band]');\n",
               "    dBindHubChip();\n"
               "    var bandBtns = $('hub-greet').querySelectorAll('[data-band]');\n")
    return html


def main():
    if not os.path.exists(SNAP):
        shutil.copyfile(HTML, SNAP)
    src = io.open(SNAP, encoding='utf-8').read()
    css = io.open(CSS_FILE, encoding='utf-8').read().rstrip('\n')
    prelude = io.open(PRELUDE, encoding='utf-8').read().rstrip('\n')
    block = io.open(BLOCK, encoding='utf-8').read().rstrip('\n')
    out = transform(src, css, prelude, block)
    io.open(HTML, 'w', encoding='utf-8').write(out)
    print('index.html updated: %d -> %d bytes (+%d)' % (
        len(src.encode('utf-8')), len(out.encode('utf-8')),
        len(out.encode('utf-8')) - len(src.encode('utf-8'))))


if __name__ == '__main__':
    main()
