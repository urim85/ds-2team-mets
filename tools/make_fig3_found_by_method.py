"""최종 보고서 그림 3(6.4): 같은 1,401명을 골랐을 때 방법별로 찾은 대사증후군 수.
숫자는 06 노트북 출력의 집계 값이다(06 3.1절 규칙, 4.1절 시험 성능, 4.3절 RF 1,401명 선별 TP).
그림 모양은 05 노트북 그림과 같은 색과 글꼴을 쓴다. 사용: python -I make_fig3_found_by_method.py <저장할 png>"""
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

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
ONE, MUTED, INK2 = '#2a78d6', '#c3c2b7', '#52514e'

CASES = 1325  # 시험 자료 4,668명 중 대사증후군
rows = [  # (이름, 찾은 수, 운영 모델인가)
    ('허리둘레 기준', 870, False),
    ('허리둘레 점수(cm)', 910, False),
    ('로지스틱 회귀(운영 모델)', 952, True),
    ('랜덤포레스트', 977, False),
]

fig, ax = plt.subplots(figsize=(7, 2.6))
y = list(range(len(rows)))[::-1]
for yi, (name, found, main) in zip(y, rows):
    ax.barh(yi, found, height=0.5, color=ONE if main else MUTED, edgecolor='#fcfcfb', linewidth=2)
    ax.text(found + 12, yi, f'{found:,}명 ({found / CASES:.0%})', va='center', fontsize=9,
            color='#0b0b0b' if main else INK2, fontweight='bold' if main else 'normal')
ax.axvline(CASES, color=INK2, linestyle=(0, (3, 3)), linewidth=1)
ax.text(CASES - 8, y[0] + 0.45, f'시험 자료의 대사증후군 {CASES:,}명', ha='right', va='bottom', fontsize=8.5, color=INK2)
ax.set_yticks(y, [r[0] for r in rows])
ax.set_xlim(0, 1400)
ax.set_ylim(-0.6, len(rows) - 0.2)
ax.set_xlabel('시험 자료에서 1,401명(30%)을 골랐을 때 찾은 대사증후군 수(명)')
ax.grid(axis='y', visible=False)
ax.set_axisbelow(True)
ax.tick_params(axis='y', length=0)
fig.tight_layout()
fig.savefig(sys.argv[1], dpi=150)
print('saved', sys.argv[1])
