"""최종 보고서에 넣는 그림 가운데 노트북에 없는 것을 그린다.
숫자는 노트북 출력의 집계 값이다(출처는 그림마다 주석). 개인 자료는 읽지 않는다.
그림 모양은 make_fig3_found_by_method.py와 같은 색과 글꼴을 쓴다.
사용: python -I make_report_figs.py <figures 폴더>
"""
import sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle
from matplotlib.ticker import PercentFormatter, FixedLocator, NullLocator

have = {f.name for f in fm.fontManager.ttflist}
plt.rcParams['font.family'] = next((f for f in ['Malgun Gothic', 'AppleGothic', 'NanumGothic'] if f in have), 'DejaVu Sans')
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams.update({
    'figure.facecolor': '#fcfcfb', 'axes.facecolor': '#fcfcfb', 'savefig.facecolor': '#fcfcfb',
    'axes.edgecolor': '#c3c2b7', 'axes.labelcolor': '#52514e', 'text.color': '#0b0b0b',
    'xtick.color': '#898781', 'ytick.color': '#52514e',
    'axes.grid': True, 'grid.color': '#e1e0d9', 'grid.linewidth': 0.6,
    'axes.spines.top': False, 'axes.spines.right': False, 'font.size': 9.5,
})
BG, INK, INK2, MUTED = '#fcfcfb', '#0b0b0b', '#52514e', '#c3c2b7'
ONE = '#2a78d6'      # 운영 모델, 강조
LIGHT = '#9cc0ee'    # 같은 묶음의 옅은 쪽
LOW = '#eb6834'      # 많이 놓침
REST = '#ebeae5'
TINT = '#eef4fc'     # 질문 상자 바탕
SAND = '#f4f3ef'     # 답 상자 바탕
# 색 검사(정상 시각 15 이상, 색각이상 8 이상, 모든 쌍): ONE·LIGHT·LOW·REST 최소 16.1/14.2, ONE·LOW·MUTED 최소 22.0/16.8

OUT = Path(sys.argv[1])


def save(fig, name):
    fig.savefig(OUT / name, dpi=200)
    plt.close(fig)
    print('saved', OUT / name)


def hidden():
    """2.1: 나이대별 '모르는 대사증후군'. 04 노트북 5절(세 진단 모두 없음), 6절(최근 2년 미수검). 조사 가중치 적용."""
    bands = ['19-39세', '40-59세', '60세 이상']
    panels = [
        ('대사증후군인 사람 가운데\n고혈압·당뇨병·이상지질혈증 진단을 받은 적 없음', [81.1, 44.2, 18.0], 37.9),
        ('성인 가운데\n최근 2년 동안 건강검진을 받지 않음', [38.8, 20.2, 24.0], None),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.35), sharey=True)
    y = [2, 1, 0]
    for ax, (title, vals, total) in zip(axes, panels):
        for yi, v, b in zip(y, vals, bands):
            main = b == '19-39세'
            ax.barh(yi, v, height=0.56, color=ONE if main else MUTED, edgecolor=BG, linewidth=2)
            ax.text(v + 2, yi, f'{v:.0f}%', va='center', fontsize=9.5, color=INK if main else INK2,
                    fontweight='bold' if main else 'normal')
        if total is not None:
            ax.axvline(total, color=INK2, linestyle=(0, (3, 3)), linewidth=1)
            ax.text(total + 1.5, -0.62, f'전체 {total:.0f}%', fontsize=8.5, color=INK2, va='bottom')
        ax.set_xlim(0, 100)
        ax.set_ylim(-0.7, 2.5)
        ax.xaxis.set_major_formatter(PercentFormatter(decimals=0))
        ax.set_title(title, fontsize=9.5, loc='left', color=INK)
        ax.grid(axis='y', visible=False)
        ax.set_axisbelow(True)
        ax.tick_params(axis='y', length=0)
    axes[0].set_yticks(y, bands)
    fig.tight_layout(w_pad=2.5)
    save(fig, 'report_hidden.png')


def box(ax, x0, x1, y0, y1, head, body, fill, edge, size=8.8, head_color=INK):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle='round,pad=0,rounding_size=1.2',
                                facecolor=fill, edgecolor=edge, linewidth=1.1))
    cx = (x0 + x1) / 2
    lines = [head] + body
    n = len(lines)
    step = 3.3
    top = (y0 + y1) / 2 + step * (n - 1) / 2
    for i, t in enumerate(lines):
        ax.text(cx, top - i * step, t, ha='center', va='center', fontsize=size + (0.4 if i == 0 else 0),
                fontweight='bold' if i == 0 else 'normal', color=head_color if i == 0 else INK2)


def arrow(ax, x0, y0, x1, y1):
    ax.annotate('', xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle='-|>', color=INK2, linewidth=1.1, mutation_scale=11, shrinkA=0, shrinkB=0))


def flow():
    """2.2: 보건소에서 쓰는 순서. 숫자 없음(2.2, 6.6 제안 내용)."""
    fig, ax = plt.subplots(figsize=(7.2, 2.55))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 36)
    ax.axis('off')
    box(ax, 0.5, 13.5, 12, 24, '보건소 상담', ['(방문한 사람)'], SAND, MUTED)
    box(ax, 17, 41.5, 10, 26, '설문·계측값 입력', ['나이, 성별, 허리둘레, 혈압', '생활습관·가족력 설문'], SAND, MUTED)
    box(ax, 45, 57.5, 12, 24, '위험 점수', ['바로 계산'], SAND, MUTED)
    box(ax, 63, 99.5, 20.5, 35.5, '점수 위 30%: 공복 채혈 먼저 예약', ['대사증후군이면 보건소 상담과', '운동·영양 관리로 연결'], TINT, ONE, head_color=ONE)
    box(ax, 63, 99.5, 0.5, 15.5, '나머지 70%: 생활습관 안내', ['다음 정기 검진 권유', 'BMI가 정상이어도 배가 나왔으면', '정기 검진에서 피검사를 받도록 안내'], SAND, MUTED)
    arrow(ax, 13.5, 18, 17, 18)
    arrow(ax, 41.5, 18, 45, 18)
    arrow(ax, 57.5, 20, 63, 27)
    arrow(ax, 57.5, 16, 63, 9)
    fig.tight_layout(pad=0.3)
    save(fig, 'report_flow.png')


def group_recall():
    """5.1: 집단별로 대사증후군 가운데 찾은 비율(운영 로지스틱, 위 30% 선별). 06 4.4절 두 번째 표."""
    total = 71.85
    groups = [
        [('남성', 75.07), ('여성', 68.26)],
        [('19-39세', 56.56), ('40-64세', 66.22), ('65세 이상', 80.56)],
        [('BMI 23 이상', 76.59), ('BMI 23 미만', 28.28)],
        [('최근 2년 검진 받음', 70.07), ('최근 2년 검진 안 받음', 76.56)],
    ]
    rows, y, cur = [], [], 0
    for g in groups[::-1]:
        for name, v in g[::-1]:
            rows.append((name, v)); y.append(cur); cur += 1
        cur += 0.6
    fig, ax = plt.subplots(figsize=(7.2, 3.25))
    cut = total - 10
    for yi, (name, v) in zip(y, rows):
        low = v < cut
        ax.barh(yi, v, height=0.62, color=LOW if low else ONE, edgecolor=BG, linewidth=2, zorder=2)
        if low:
            ax.text(v + 1.2, yi, f'{v:.0f}%  많이 놓침', va='center', fontsize=9, color=INK, fontweight='bold')
        else:
            ax.text(v - 1.2, yi, f'{v:.0f}%', va='center', ha='right', fontsize=9, color='#ffffff', fontweight='bold', zorder=3)
    top = max(y) + 0.75
    ax.axvline(total, color=INK2, linewidth=1, zorder=1)
    ax.text(total + 0.8, top, f'전체 {total:.0f}%', fontsize=8.5, color=INK2, va='bottom')
    ax.axvline(cut, color=INK2, linestyle=(0, (3, 3)), linewidth=1, zorder=1)
    ax.text(cut - 0.8, top, f'대응 기준 {cut:.0f}%', fontsize=8.5, color=INK2, va='bottom', ha='right')
    ax.set_yticks(y, [r[0] for r in rows])
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.6, top + 0.9)
    ax.xaxis.set_major_formatter(PercentFormatter(decimals=0))
    ax.set_xlabel('그 집단의 대사증후군 가운데 위 30% 선별로 찾은 비율(시험 자료)')
    ax.grid(axis='y', visible=False)
    ax.set_axisbelow(True)
    ax.tick_params(axis='y', length=0)
    fig.tight_layout()
    save(fig, 'report_group_recall.png')


def story():
    """6장 첫머리: 결과의 흐름. 숫자는 보고서 본문(숫자표)과 같다."""
    steps = [
        ('무엇이 다른가', '6.2 · RQ1', ['허리둘레 차이가 가장 크다(평균 13cm).', '생활습관·가족력은 차이가 작지만 모델 입력으로 남긴다.']),
        ('어떤 사람들이 있나', '6.3 · RQ3', ['네 유형으로 나뉘고, 대사증후군 비율은 3.5-55%.', '경계가 흐려서 유형은 상담 방향을 정하는 데 쓴다.']),
        ('누구부터 채혈할까', '6.4 · RQ2, 5.1', ['점수 위 30%를 검사해 대사증후군의 72%를 찾는다', '(허리둘레 기준 66%). BMI 정상·젊은 층은 놓치기 쉽다.']),
        ('다른 자료에서도 통하나', '6.5', ['공단 검진 약 100만 명에서 AUC 0.87(0.02 하락).', '순서는 믿을 만하고, 확률은 현장 자료로 다시 맞춘다.']),
        ('보건소에서 어떻게 쓰나', '6.6', ['월 500명 상담이면 150명 채혈로 약 100명을 찾는다.', '허리둘레 기준보다 한 달에 약 9명 더 찾는다.']),
    ]
    fig, ax = plt.subplots(figsize=(7.2, 4.3))
    W, H = 100, 60
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis('off')
    rh, gap = 9.6, 2.3
    for i, (q, ref, ans) in enumerate(steps):
        y1 = H - 0.5 - i * (rh + gap)
        y0 = y1 - rh
        cy = (y0 + y1) / 2
        last = i == len(steps) - 1
        ax.add_patch(Circle((3.2, cy), 2.4, facecolor=ONE if last else '#ffffff', edgecolor=ONE, linewidth=1.1))
        ax.text(3.2, cy, str(i + 1), ha='center', va='center', fontsize=9.5, fontweight='bold', color='#ffffff' if last else ONE)
        ax.add_patch(FancyBboxPatch((7.5, y0), 25, rh, boxstyle='round,pad=0,rounding_size=1.2',
                                    facecolor=ONE if last else TINT, edgecolor=ONE, linewidth=1.1))
        ax.text(20, cy + 1.6, q, ha='center', va='center', fontsize=9.6, fontweight='bold', color='#ffffff' if last else INK)
        ax.text(20, cy - 2.2, ref, ha='center', va='center', fontsize=8, color='#ffffff' if last else INK2)
        arrow(ax, 33.2, cy, 36.2, cy)
        ax.add_patch(FancyBboxPatch((37, y0), 62.5, rh, boxstyle='round,pad=0,rounding_size=1.2',
                                    facecolor=SAND, edgecolor='none'))
        ax.text(39, cy + 1.9, ans[0], ha='left', va='center', fontsize=9, color=INK)
        ax.text(39, cy - 1.9, ans[1], ha='left', va='center', fontsize=9, color=INK)
        if not last:
            arrow(ax, 20, y0 - 0.1, 20, y0 - gap + 0.1)
    fig.tight_layout(pad=0.3)
    save(fig, 'report_story.png')


def odds():
    """6.4: 운영 모델(허리둘레 포함 로지스틱)의 오즈비와 95% 신뢰구간. 06 3.2절 출력.
    숫자 변수는 학습 자료의 사분위 범위(RobustScaler) 단위다: 허리둘레 15.0cm, 나이 26세, 수축기 혈압 21mmHg
    (학습 자료 10,889명에서 계산, 세 변수 모두 빈칸 없음)."""
    rows = [
        ('허리둘레 15cm 더 큼', 10.2634, 9.1925, 11.4591),
        ('나이 26세 더 많음', 2.4996, 2.2304, 2.8012),
        ('수축기 혈압 21mmHg 더 높음', 1.5611, 1.4086, 1.7301),
        ('당뇨병 가족력 있음', 1.5687, 1.3882, 1.7727),
        ('현재 흡연', 1.5628, 1.3373, 1.8264),
        ('유산소 운동 실천', 0.8238, 0.7333, 0.9255),
    ]
    fig, ax = plt.subplots(figsize=(7.2, 2.6))
    y = list(range(len(rows)))[::-1]
    for yi, (name, orr, lo, hi) in zip(y, rows):
        ax.plot([lo, hi], [yi, yi], color=ONE, linewidth=2, solid_capstyle='round')
        ax.plot(orr, yi, 'o', color=ONE, markersize=7, markeredgecolor=BG, markeredgewidth=1.5)
        right = orr > 1
        ax.text(hi * 1.07 if right else lo / 1.07, yi, f'{orr:.1f}배', va='center', ha='left' if right else 'right',
                fontsize=9, color=INK, fontweight='bold' if orr > 5 else 'normal')
    ax.axvline(1, color=INK2, linewidth=1)
    ax.text(1.03, max(y) + 0.55, '1배 = 차이 없음', fontsize=8.5, color=INK2, va='bottom')
    ax.set_xscale('log')
    ax.xaxis.set_major_locator(FixedLocator([0.5, 1, 2, 5, 10, 15]))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.set_xticklabels(['0.5', '1', '2', '5', '10', '15'])
    ax.set_xlim(0.5, 18)
    ax.set_ylim(-0.6, max(y) + 1.1)
    ax.set_yticks(y, [r[0] for r in rows])
    ax.set_xlabel('다른 조건이 같을 때 대사증후군일 가능성(오즈)이 몇 배인가(로그 눈금)')
    ax.grid(axis='y', visible=False)
    ax.set_axisbelow(True)
    ax.tick_params(axis='y', length=0)
    fig.tight_layout()
    save(fig, 'report_odds.png')


def external():
    """6.5: 공통 변수 모델의 외부 검증. 06 5.1절(AUC 0.8861, 0.8691), 부록 G(평가용 절반: 평균 예측 18.80%,
    실제 20.84%, 다시 맞춘 뒤 20.79%)."""
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.1), gridspec_kw={'width_ratios': [1, 1]})
    ax = axes[0]
    pts = [('국민건강영양조사\n시험 자료', 0.8861), ('공단 검진 2017\n(약 100만 명)', 0.8691)]
    y = [1, 0]
    for yi, (name, v) in zip(y, pts):
        ax.plot([0.5, v], [yi, yi], color=REST, linewidth=6, solid_capstyle='butt')
        ax.plot(v, yi, 'o', color=ONE, markersize=8, markeredgecolor=BG, markeredgewidth=1.5)
        ax.text(v + 0.015, yi, f'{v:.3f}', va='center', fontsize=9, color=INK)
    ax.set_xlim(0.5, 1.0)
    ax.set_ylim(-0.6, 1.6)
    ax.set_yticks(y, [p[0] for p in pts])
    ax.set_title('순위 성능(AUC): 0.017 낮아짐', fontsize=9.5, loc='left')
    ax.set_xlabel('0.5 = 동전 던지기, 1 = 완벽')
    ax.grid(axis='y', visible=False)
    ax.tick_params(axis='y', length=0)

    ax = axes[1]
    actual = 20.84
    bars = [('처음 예측', 18.80, LIGHT), ('다시 맞춘 뒤', 20.79, ONE)]
    y = [1, 0]
    for yi, (name, v, c) in zip(y, bars):
        ax.barh(yi, v, height=0.56, color=c, edgecolor=BG, linewidth=2, zorder=2)
        ax.text(v - 0.6, yi, f'{v:.0f}%', va='center', ha='right', fontsize=9, fontweight='bold',
                color=INK if c == LIGHT else '#ffffff', zorder=3)
    ax.axvline(actual, color=INK2, linestyle=(0, (3, 3)), linewidth=1, zorder=1)
    ax.text(actual + 0.6, 1.45, f'실제 비율 {actual:.0f}%', fontsize=8.5, color=INK2, va='center')
    ax.set_xlim(0, 30)
    ax.set_ylim(-0.6, 1.75)
    ax.xaxis.set_major_formatter(PercentFormatter(decimals=0))
    ax.set_yticks(y, [b[0] for b in bars])
    ax.set_title('공단 자료의 평균 예측 확률', fontsize=9.5, loc='left')
    ax.grid(axis='y', visible=False)
    ax.set_axisbelow(True)
    ax.tick_params(axis='y', length=0)
    fig.tight_layout(w_pad=3)
    save(fig, 'report_external.png')


def waffle():
    """6.6: 월 500명 상담 예시. 유병률 28%(500 × 0.28 = 140명), 위 30%(150명) 채혈, 찾은 비율 72%(140 × 0.7185 = 약 100명).
    허리둘레 기준은 140 × 0.6566 = 약 92명. 06 4.1절 재현율과 숫자표의 6.6 계산."""
    rows, n = 10, 500
    cols = n // rows
    kinds = [('found', 100), ('tnot', 50), ('miss', 40), ('rest', 310)]
    color = {'found': ONE, 'tnot': LIGHT, 'miss': LOW, 'rest': REST}
    seq = [k for k, c in kinds for _ in range(c)]
    assert len(seq) == n
    fig, ax = plt.subplots(figsize=(7.2, 2.35))
    s, g = 1.0, 0.2
    for i, k in enumerate(seq):  # 열 단위로 채워서 채혈한 150명이 왼쪽 15열에 모이게 한다
        c, r = divmod(i, rows)
        ax.add_patch(Rectangle((c * s, -r * s), s - g, s - g, facecolor=color[k], edgecolor='none'))
    ax.set_xlim(-0.3, cols + 0.1)
    ax.set_ylim(-rows - 4.0, 3.0)
    ax.set_aspect('equal')
    ax.axis('off')
    # 위쪽 묶음 표시: 채혈한 150명(15열), 채혈하지 않은 350명(35열)
    for x0, x1, label in [(0, 15, '위 30% = 150명에게 채혈'), (15, cols, '나머지 350명은 채혈하지 않음')]:
        ax.plot([x0 + 0.05, x1 - g - 0.05], [1.35, 1.35], color=INK2, linewidth=1)
        for xx in (x0 + 0.05, x1 - g - 0.05):
            ax.plot([xx, xx], [1.35, 0.95], color=INK2, linewidth=1)
        ax.text((x0 + x1 - g) / 2, 1.6, label, ha='center', va='bottom', fontsize=9, color=INK)
    items = [
        ('found', '채혈해서 찾음 약 100명'),
        ('tnot', '채혈했지만 아님 약 50명'),
        ('miss', '채혈하지 않아 놓침 약 40명'),
        ('rest', '채혈하지 않음, 아님 약 310명'),
    ]
    spots = [(0, -rows - 1.4), (0, -rows - 3.0), (25, -rows - 1.4), (25, -rows - 3.0)]
    for (x, yy), (k, label) in zip(spots, items):
        ax.add_patch(Rectangle((x, yy - 0.4), 0.8, 0.8, facecolor=color[k], edgecolor='none'))
        ax.text(x + 1.3, yy, label, va='center', fontsize=8.8, color=INK, fontweight='bold' if k == 'found' else 'normal')
    fig.tight_layout(pad=0.3)
    save(fig, 'report_waffle.png')


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    hidden()
    flow()
    group_recall()
    story()
    odds()
    external()
    waffle()
