# -*- coding: utf-8 -*-
"""index.html 을 조립한다: 기존 head + 기존 style + v1.1 extra.css + tail.html + QUESTIONS 리터럴."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')

old = open(os.path.join(TOOLS, 'old_index_base.html'), encoding='utf-8').read().splitlines()
# old_index_base.html 은 v1.0 index.html 의 복사본(원본 백업).
style_start = old.index('<style>')
style_end = old.index('</style>')
head = '\n'.join(old[:style_start])
base_css = '\n'.join(old[style_start + 1:style_end])
extra_css = open(os.path.join(TOOLS, 'extra.css'), encoding='utf-8').read()
extra_v30_css = open(os.path.join(TOOLS, 'extra_v30.css'), encoding='utf-8').read()
extra_v40_css = open(os.path.join(TOOLS, 'extra_v40.css'), encoding='utf-8').read()
extra_v50_css = open(os.path.join(TOOLS, 'extra_v50.css'), encoding='utf-8').read()
extra_b0_css = open(os.path.join(TOOLS, 'extra_b0.css'), encoding='utf-8').read()
tail = open(os.path.join(TOOLS, 'tail.html'), encoding='utf-8').read()
questions = open(os.path.join(TOOLS, 'questions_literal.js.txt'), encoding='utf-8').read()

out = head + '\n<style>\n' + base_css + '\n' + extra_css + '\n' + extra_v30_css + '\n' + extra_v40_css + '\n' + extra_v50_css + '\n' + extra_b0_css + '\n</style>\n' + tail
assert '/*__QUESTIONS__*/' in out
out = out.replace('/*__QUESTIONS__*/', questions)
# imgdata-*.js 파일 수에 맞춰 <script> 태그를 만든다 (imgdata-1.js 태그는 tail 에 이미 있음).
imgs = sorted(
    (f for f in os.listdir(APP) if f.startswith('imgdata-') and f.endswith('.js')),
    key=lambda x: int(x.split('-')[1].split('.')[0]) if x.split('-')[1].split('.')[0].isdigit() else 999
)
extra_tags = '\n'.join('<script src="%s"></script>' % f for f in imgs if f != 'imgdata-1.js')
assert '<!--__IMGDATA__-->' in out
out = out.replace('<!--__IMGDATA__-->', extra_tags)

path = os.path.join(APP, 'index.html')
with open(path, 'w', encoding='utf-8') as f:
    f.write(out)
print('wrote', path, os.path.getsize(path), 'bytes')
