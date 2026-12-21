# -*- coding: utf-8 -*-
"""Phase B-4: index.html 에 영어 파닉스 600단어 보강(라벨·단계 카드 문구·헤드 카운트)을 적용한다.

index_before_b4.html 스냅숏(최초 1회 생성)에서 시작해 매번 같은 결과를 만든다(멱등).
b3_english_block.js → b4_english_block.js 도 같은 치환으로 만든다.
"""
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
HTML = os.path.join(APP, 'index.html')
SNAP = os.path.join(TOOLS, 'index_before_b4.html')
BLOCK_B3 = os.path.join(TOOLS, 'b3_english_block.js')
BLOCK_B4 = os.path.join(TOOLS, 'b4_english_block.js')


def rep(html, old, new, n=1):
    c = html.count(old)
    assert c == n, 'expected %d got %d: %r' % (n, c, old[:110])
    return html.replace(old, new)


def transform(html):
    html = rep(html,
               "'<span class=\"subject-desc\">E0~E6 + 하트워드 · 339단어 — 파닉스 완주!</span>' +",
               "'<span class=\"subject-desc\">E0~E6 + 하트워드 · 600단어 — 파닉스 완주!</span>' +")
    html = rep(html,
               "    var w4 = counts.stages.E4 ? counts.stages.E4.words : 0;",
               "    var w1 = counts.stages.E1 ? counts.stages.E1.words : 0;\n"
               "    var w2 = counts.stages.E2 ? counts.stages.E2.words : 0;\n"
               "    var w3 = counts.stages.E3 ? counts.stages.E3.words : 0;\n"
               "    var w4 = counts.stages.E4 ? counts.stages.E4.words : 0;")
    html = rep(html,
               "'<p class=\"en-head-sub\">E0 알파벳 ' + counts.letters + ' · E1 30 · E2 60 · E3 60 · E4 ' + w4 + ' · E5 ' + w5 + ' · E6 ' + w6 + '단어",
               "'<p class=\"en-head-sub\">E0 알파벳 ' + counts.letters + ' · E1 ' + w1 + ' · E2 ' + w2 + ' · E3 ' + w3 + ' · E4 ' + w4 + ' · E5 ' + w5 + ' · E6 ' + w6 + '단어")
    html = rep(html,
               "    { id: 'E1', name: '단모음 a·i·o', sub: 'CVC 30단어 · 음소 8 · 문장 5' },",
               "    { id: 'E1', name: '단모음 a·i·o', sub: 'CVC 70단어 · 음소 8 · 문장 11' },")
    html = rep(html,
               "    { id: 'E2', name: '단모음 u·e + 자음', sub: 'CVC 60단어 · 음소 18 · 문장 10' },",
               "    { id: 'E2', name: '단모음 u·e + 자음', sub: 'CVC 100단어 · 음소 18 · 문장 16' },")
    html = rep(html,
               "    { id: 'E3', name: '이중자음·연속자음', sub: '60단어 · 음소 12 · 문장 10' },",
               "    { id: 'E3', name: '이중자음·연속자음', sub: '110단어 · 음소 12 · 문장 16' },")
    html = rep(html,
               "    { id: 'E4', name: '매직 E (무음 e)', sub: 'VCe 60단어 · 짝꿍 20 · 음소 5 · 문장 10' },",
               "    { id: 'E4', name: '매직 E (무음 e)', sub: 'VCe 100단어 · 짝꿍 20 · 음소 5 · 문장 16' },")
    html = rep(html,
               "    { id: 'E5', name: 'R-조절 모음', sub: 'ar·or·er·ir·ur 55단어 · 음소 6 · 문장 10' },",
               "    { id: 'E5', name: 'R-조절 모음', sub: 'ar·or·er·ir·ur 95단어 · 음소 6 · 문장 16' },")
    html = rep(html,
               "    { id: 'E6', name: '모음팀·이중모음·묵음', sub: 'ee·ea·ai·oa·oo·igh·kn·wr·mb 74단어 · 음소 15 · 문장 10' }",
               "    { id: 'E6', name: '모음팀·이중모음·묵음', sub: 'ee·ea·ai·oa·oo·igh·kn·wr·mb 125단어 · 음소 15 · 문장 16' }")
    html = rep(html,
               "     Phase B-3 — 영어 파닉스 E0~E6 + Dolch 220 하트워드 (완주)\n"
               "     - E0 알파벳 26글자 · E1 CVC 30단어 · E2 u·e 60단어 · E3 이중자음 60단어 · E4 매직 E 60단어 · E5 R-조절 55단어 · E6 모음팀·묵음 74단어",
               "     Phase B-4 — 영어 파닉스 E0~E6 · 600단어 + Dolch 220 하트워드 (보강 완료)\n"
               "     - E0 알파벳 26글자 · E1 CVC 70단어 · E2 u·e 100단어 · E3 이중자음·블렌드 110단어 · E4 매직 E 100단어 · E5 R-조절 95단어 · E6 모음팀·묵음 125단어 = 600단어 · 문장 91")
    return html


def main():
    if not os.path.exists(SNAP):
        shutil.copyfile(HTML, SNAP)
    src = open(SNAP, encoding='utf-8').read()
    out = transform(src)
    open(HTML, 'w', encoding='utf-8').write(out)
    # b3 block source → b4 block source
    block = open(BLOCK_B3, encoding='utf-8').read()
    block = block.replace(
        "     Phase B-3 — 영어 파닉스 E0~E6 + Dolch 220 하트워드 (완주)\n"
        "     - E0 알파벳 26글자 · E1 CVC 30단어 · E2 u·e 60단어 · E3 이중자음 60단어 · E4 매직 E 60단어 · E5 R-조절 55단어 · E6 모음팀·묵음 74단어",
        "     Phase B-4 — 영어 파닉스 E0~E6 · 600단어 + Dolch 220 하트워드 (보강 완료)\n"
        "     - E0 알파벳 26글자 · E1 CVC 70단어 · E2 u·e 100단어 · E3 이중자음·블렌드 110단어 · E4 매직 E 100단어 · E5 R-조절 95단어 · E6 모음팀·묵음 125단어 = 600단어 · 문장 91")
    block = block.replace(
        "    { id: 'E1', name: '단모음 a·i·o', sub: 'CVC 30단어 · 음소 8 · 문장 5' },",
        "    { id: 'E1', name: '단모음 a·i·o', sub: 'CVC 70단어 · 음소 8 · 문장 11' },")
    block = block.replace(
        "    { id: 'E2', name: '단모음 u·e + 자음', sub: 'CVC 60단어 · 음소 18 · 문장 10' },",
        "    { id: 'E2', name: '단모음 u·e + 자음', sub: 'CVC 100단어 · 음소 18 · 문장 16' },")
    block = block.replace(
        "    { id: 'E3', name: '이중자음·연속자음', sub: '60단어 · 음소 12 · 문장 10' },",
        "    { id: 'E3', name: '이중자음·연속자음', sub: '110단어 · 음소 12 · 문장 16' },")
    block = block.replace(
        "    { id: 'E4', name: '매직 E (무음 e)', sub: 'VCe 60단어 · 짝꿍 20 · 음소 5 · 문장 10' },",
        "    { id: 'E4', name: '매직 E (무음 e)', sub: 'VCe 100단어 · 짝꿍 20 · 음소 5 · 문장 16' },")
    block = block.replace(
        "    { id: 'E5', name: 'R-조절 모음', sub: 'ar·or·er·ir·ur 55단어 · 음소 6 · 문장 10' },",
        "    { id: 'E5', name: 'R-조절 모음', sub: 'ar·or·er·ir·ur 95단어 · 음소 6 · 문장 16' },")
    block = block.replace(
        "    { id: 'E6', name: '모음팀·이중모음·묵음', sub: 'ee·ea·ai·oa·oo·igh·kn·wr·mb 74단어 · 음소 15 · 문장 10' }",
        "    { id: 'E6', name: '모음팀·이중모음·묵음', sub: 'ee·ea·ai·oa·oo·igh·kn·wr·mb 125단어 · 음소 15 · 문장 16' }")
    block = block.replace(
        "    var w4 = counts.stages.E4 ? counts.stages.E4.words : 0;",
        "    var w1 = counts.stages.E1 ? counts.stages.E1.words : 0;\n"
        "    var w2 = counts.stages.E2 ? counts.stages.E2.words : 0;\n"
        "    var w3 = counts.stages.E3 ? counts.stages.E3.words : 0;\n"
        "    var w4 = counts.stages.E4 ? counts.stages.E4.words : 0;")
    block = block.replace(
        "'<p class=\"en-head-sub\">E0 알파벳 ' + counts.letters + ' · E1 30 · E2 60 · E3 60 · E4 ' + w4 + ' · E5 ' + w5 + ' · E6 ' + w6 + '단어",
        "'<p class=\"en-head-sub\">E0 알파벳 ' + counts.letters + ' · E1 ' + w1 + ' · E2 ' + w2 + ' · E3 ' + w3 + ' · E4 ' + w4 + ' · E5 ' + w5 + ' · E6 ' + w6 + '단어")
    open(BLOCK_B4, 'w', encoding='utf-8').write(block)
    print('index.html updated: %d -> %d bytes' % (len(src.encode('utf-8')), len(out.encode('utf-8'))))


if __name__ == '__main__':
    main()
