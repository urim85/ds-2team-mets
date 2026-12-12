"""발표 덱 RQ3 장을 대신할 슬라이드 3장(.pptx): ① 군집화(K 고르기와 K=4 선택 이유), ② PCA(주성분 지도와 주성분 표), ③ 결과.
Google Slides에서 '파일 > 슬라이드 가져오기'로 넣는다.
덱 모양에 맞춘다: 흰 바탕, 왼쪽 위 작은 구분 글씨, 큰 제목, 그림. 그림 아래에 읽는 법을 짧게 적는다.
그림은 make_slide_rq3.py가 만든다. 사용: python -I make_slide_rq3_pptx.py <figures 폴더> <저장할 pptx>"""
import sys
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn

fig, out = Path(sys.argv[1]), Path(sys.argv[2])
INK, INK2 = RGBColor(0x0B, 0x0B, 0x0B), RGBColor(0x52, 0x51, 0x4E)
HEAD, TINT, WHITE = RGBColor(0xF2, 0xF1, 0xEE), RGBColor(0xEA, 0xF2, 0xFD), RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(10), Inches(5.625)
blank = prs.slide_layouts[6]


def text(slide, x, y, w, h, paras, size, name, color=INK):
    """paras: 문단 목록. 문단 하나는 (문장, 굵게) 목록이다."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(3)
        for s, bold in para:
            r = p.add_run()
            r.text = s
            r.font.size, r.font.bold, r.font.name = Pt(size), bold, 'Arial'
            r.font.color.rgb = color
            rpr = r._r.get_or_add_rPr()
            rpr.append(rpr.makeelement(qn('a:ea'), {'typeface': 'Malgun Gothic'}))
    return tb


def lines(*ss):
    return [[(s, False)] for s in ss]


def frame(slide, label, title):
    text(slide, 0.3, 0.18, 6, 0.3, lines(label), 11, '구분')
    text(slide, 0.45, 0.48, 9.2, 0.6, lines(title), 28, '제목')


def table(slide, x, y, colw, rowh, rows, name, size=12):
    """rows: (칸 문장 목록, 모양). 모양은 head(머리줄), tint(색칠한 줄), body, muted(흐린 글씨) 가운데 하나다.
    표 스타일은 쓰지 않고 칸 색과 아래 선을 직접 넣는다(Google Slides로 가져가도 모양이 그대로 남게)."""
    gf = slide.shapes.add_table(len(rows), len(colw), Inches(x), Inches(y), Inches(sum(colw)), Inches(rowh * len(rows)))
    gf.name = name
    tbl = gf.table
    tblPr = tbl._tbl.tblPr
    tblPr.set('firstRow', '0')
    tblPr.set('bandRow', '0')
    sid = tblPr.find(qn('a:tableStyleId'))
    if sid is None:
        sid = tblPr.makeelement(qn('a:tableStyleId'), {})
        tblPr.append(sid)
    sid.text = '{2D5ABB26-0587-4C30-8999-92F81FD0307C}'   # No Style, No Grid
    for j, w in enumerate(colw):
        tbl.columns[j].width = Inches(w)
    for i, (cells, kind) in enumerate(rows):
        tbl.rows[i].height = Inches(rowh)
        for j, s in enumerate(cells):
            cell = tbl.cell(i, j)
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.margin_top = cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = {'head': HEAD, 'tint': TINT}.get(kind, WHITE)
            tcPr = cell._tc.get_or_add_tcPr()
            for k, tag in enumerate(['a:lnL', 'a:lnR', 'a:lnT', 'a:lnB']):   # 선은 칸 색보다 앞에 와야 한다
                ln = tcPr.makeelement(qn(tag), {'w': str(Emu(12700 if kind == 'head' else 9525))})
                if tag == 'a:lnB':
                    sf = ln.makeelement(qn('a:solidFill'), {})
                    sf.append(sf.makeelement(qn('a:srgbClr'), {'val': '8A8984' if kind == 'head' else 'D6D5CF'}))
                    ln.append(sf)
                else:
                    ln.append(ln.makeelement(qn('a:noFill'), {}))
                tcPr.insert(k, ln)
            para = cell.text_frame.paragraphs[0]
            para.alignment = PP_ALIGN.CENTER if j == 1 else PP_ALIGN.LEFT
            r = para.add_run()
            r.text = s
            r.font.size, r.font.bold, r.font.name = Pt(size), kind == 'head', 'Arial'
            r.font.color.rgb = INK2 if kind == 'muted' else INK
            rpr = r._r.get_or_add_rPr()
            rpr.append(rpr.makeelement(qn('a:ea'), {'typeface': 'Malgun Gothic'}))
    return gf


def box(slide, x, y, w, h, paras, name, fill=None, line=None, size=12):
    """둥근 네모 안에 가운데 맞춘 글. paras는 text()와 같은 모양이다."""
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.name = name
    sh.adjustments[0] = 0.12
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(2)
    sh.shadow.inherit = False
    tf = sh.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.06)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for i, para in enumerate(paras):
        pg = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        pg.alignment = PP_ALIGN.CENTER
        for s, bold in para:
            r = pg.add_run()
            r.text = s
            r.font.size, r.font.bold, r.font.name = Pt(size), bold, 'Arial'
            r.font.color.rgb = INK
            rpr = r._r.get_or_add_rPr()
            rpr.append(rpr.makeelement(qn('a:ea'), {'typeface': 'Malgun Gothic'}))
    return sh


def notes(slide, *ss):
    slide.notes_slide.notes_text_frame.text = '\n'.join(ss)


# ① 군집화: K 고르기 세 질문(05 4.1절)과 K=3 → K=4에서 고위험 묶음이 나뉜 것(05 4.4절 끝 교차표)
s = prs.slides.add_slide(blank)
frame(s, 'RQ3 군집분석 · ① 군집화', 'K=4 선택: 다시 해도 같고, 고위험군을 둘로 나눔')
s.shapes.add_picture(str(fig / '05_slide_k_select.png'), Inches(0.45), Inches(1.12), width=Inches(9.1)).name = 'K 고르기'
text(s, 0.45, 3.93, 1.7, 0.7, [[('왜 3이 아닌 4?', True)], [('K=3 → K=4', False)]], 12, '나뉨 설명')
box(s, 2.15, 3.9, 2.25, 0.72, [[('K=3 고위험 묶음', True)], [('4,933명, 대사증후군 50%', False)]], '나뉘기 전',
    fill=RGBColor(0xF2, 0xF1, 0xEE))
text(s, 4.43, 4.02, 0.3, 0.5, [[('→', True)]], 20, '화살표')
box(s, 4.78, 3.9, 2.3, 0.72, [[('고령 복부형 2,806명', True)], [('나이 많고 배가 나옴', False)]], '고령 복부형',
    line=RGBColor(0xF2, 0xA6, 0x00))   # 고령 복부형 색(make_slide_rq3.py TYPE_COLOR)
text(s, 7.11, 4.02, 0.25, 0.5, [[('+', True)]], 20, '더하기')
box(s, 7.35, 3.9, 2.25, 0.72, [[('중년 비만형 2,121명', True)], [('더 젊고 비만', False)]], '중년 비만형',
    line=RGBColor(0xEC, 0x46, 0x47))   # 중년 비만형 색
text(s, 0.45, 4.98, 9.2, 0.4,
     [[('방법  ', True), ('채혈 없이 얻는 9개 값(나이, BMI, 허리-키 비, 혈압, 생활습관)으로 K-평균 분류', False)]], 12.5, '방법')
notes(s, '몇 개로 나눌지 세 가지 질문으로 봤습니다. 파란 띠가 4개 자리입니다.',
      '첫째, 묶음을 늘리면 묶음 안 흩어짐이 꾸준히 줄어서 꺾이는 곳이 없었습니다. 이것으로는 정할 수 없었습니다.',
      '둘째, 유형끼리 떨어진 정도는 몇 개로 나눠도 기준 0.25보다 낮았습니다. 사람들이 딱 나뉘지 않고 이어져 있다는 뜻입니다.',
      '셋째, 여러 번 다시 돌려도 같은 답이 나오는지 봤습니다. 2개, 4개, 5개가 기준을 넘었습니다. 5개는 유형끼리 떨어진 정도가 4개보다 낮았습니다.',
      '그래서 4개를 골랐습니다. 3개로 나누면 위험이 높은 사람 4,933명이 한 묶음에 들어갑니다. 4개로 나누면 나이 많고 배가 나온 사람과 더 젊고 비만인 사람으로 나뉩니다. 두 집단은 상담 내용이 달라서 나눠 보는 것이 쓸모 있습니다.')

# ② PCA: 왼쪽 주성분 지도, 오른쪽 주성분이 담은 내용 표
s = prs.slides.add_slide(blank)
frame(s, 'RQ3 군집분석 · ② PCA', 'PCA 확인: 경계는 겹치지만 유형 구조는 비슷')
s.shapes.add_picture(str(fig / '05_slide_pca.png'), Inches(0.45), Inches(1.15), width=Inches(5.1)).name = '주성분 지도'
# 정보 비율과 쉬운 이름은 make_slide_rq3.py가 다시 계산해 출력한 값(학습 자료, 적재값)에서 왔다. NOTES 발표 RQ3 항목 참고
table(s, 5.75, 1.2, [1.2, 0.9, 1.75], 0.36, [
    (['주성분', '담은 정보', '쉬운 이름'], 'head'),
    (['주성분 1', '25%', '체격·혈압'], 'tint'),
    (['주성분 2', '14%', '나이'], 'tint'),
    (['주성분 3', '13%', '운동(걷기·근력)'], 'body'),
    (['주성분 4', '12%', '수면 ↔ 앉은 시간'], 'body'),
    (['주성분 5', '10%', '음주'], 'body'),
    (['주성분 6~9', '합 25%', '나머지'], 'muted'),
], '주성분 표')
text(s, 5.75, 3.85, 3.85, 0.65, lines('색칠한 두 줄 = 왼쪽 지도의 가로·세로축',
                                     '주성분 3개 이상으로 다시 네 묶음 →',
                                     '원래 유형과 비슷(일치도 0.75~0.83)'), 11.5, '표 설명', INK2)
text(s, 0.6, 4.3, 5.0, 0.5, lines('9개 값을 주성분 2개로 줄여 그린 지도, 점 하나가 한 사람',
                                 '색이 섞인 곳이 많음 → 유형 사이 경계가 뚜렷하지 않음'), 11.5, '지도 설명', INK2)
text(s, 0.45, 4.98, 9.2, 0.55,
     [[('PCA(주성분 분석)  ', True), ('여러 값을 섞어, 사람 사이 차이를 많이 담는 몇 개 축(주성분)으로 요약하는 방법', False)],
      [('줄인 정도  ', True), ('9개 값 → 주성분 9개, 앞의 2개에 정보 39%, 3개에 53%, 5개에 75%', False)]], 12.5, 'PCA 뜻')
notes(s, 'PCA는 여러 값을 섞어서 몇 개의 축으로 줄이는 방법입니다. 이 축을 주성분이라고 합니다.',
      '9개 값에서 주성분 9개가 나오고, 앞쪽일수록 정보를 많이 담습니다. 오른쪽 표가 앞의 다섯 개입니다.',
      '주성분 1은 허리, 체격, 혈압이 함께 큰 정도로, 정보의 25%를 담아 가장 큽니다. 나머지는 나이, 운동, 수면, 음주로 10~14%씩 비슷합니다. 생활습관끼리는 서로 관련이 약해서 하나로 묶이지 않기 때문입니다.',
      '왼쪽은 주성분 1과 2로 사람들을 찍은 지도입니다. 색이 섞여 있어서 유형 사이 경계가 뚜렷하지 않습니다.',
      '주성분 3개 이상으로 다시 네 묶음으로 나누면 원래 유형과 비슷하게 나옵니다. 방법을 바꿔도 결과가 크게 달라지지 않는다는 확인입니다.')

# ③ 결과
s = prs.slides.add_slide(blank)
frame(s, 'RQ3 군집분석 · ③ 결과', '건강 유형별 대사증후군 비율: 3~55%')
s.shapes.add_picture(str(fig / '05_slide_prev.png'), Inches(0.45), Inches(1.2), width=Inches(5.0)).name = '유형별 대사증후군 비율'
rows = [  # (막대 중심 높이(인치), 특징, 상담 방향). 막대 중심은 그림 높이의 0.139, 0.338, 0.536, 0.734 지점이다
    (1.63, '평균 41세, 마른 체형, 여성이 많음', '→ 생활습관 안내, 정기 검진'),
    (2.24, '평균 55세, 근력운동 주 4일 넘게', '→ 지금 습관 유지, 혈압·혈당 확인'),
    (2.85, '평균 68세, BMI는 보통인데 배가 나옴', '→ 채혈 권고, 걷기 운동'),
    (3.46, '평균 50세, 비만, 음주·흡연이 많음', '→ 채혈 먼저, 체중·음주·흡연 상담'),
]
for i, (yc, who, act) in enumerate(rows):
    text(s, 5.75, yc - 0.27, 3.9, 0.55, [[(who, False)], [(act, True)]], 12, f'유형 {i + 1}')
text(s, 0.6, 4.4, 9.0, 0.3, lines('나이·성별을 맞춰도, 따로 떼어 둔 시험 자료에서도 같은 순서'), 11.5, '그림 설명', INK2)
text(s, 0.45, 4.95, 9.2, 0.4, [[('→ 채혈 대상은 개인 위험 점수로, 상담 방향은 유형으로', True)]], 14, '결론')
notes(s, '묶음마다 대사증후군 비율이 크게 다릅니다. 젊은 마른형은 3%, 중년 비만형은 55%입니다.',
      '따로 떼어 둔 시험 자료에서도 같았고, 나이와 성별을 맞춰도 차이가 남았습니다.',
      '다만 경계가 흐리기 때문에 피를 뽑을 사람은 한 사람씩 계산한 위험 점수로 고릅니다.',
      '묶음은 상담할 때 무슨 이야기를 할지 정하는 데 씁니다. 오른쪽이 유형별 상담 방향입니다.')

prs.save(out)
print('saved', out)
