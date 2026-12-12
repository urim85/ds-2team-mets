"""발표 RQ3 슬라이드용 그림 세 장: K 고르기 과정, PCA 주성분 지도, 유형별 대사증후군 비율.
05 노트북 4절과 같은 방법을 쓴다. 군집 변수 9개를 학습 자료 중앙값으로 채우고 표준화한 뒤 주성분 2개를 구한다.
군집 번호는 05가 저장한 data/modeling/knhanes_clusters.csv를 그대로 쓴다. K 고르기 그림의 숫자는 05 4.1절 출력이다. 슬라이드 ②의 주성분 표와 다시 나눈 결과(05 4.2절)는 여기서 다시 계산해 확인하고 출력만 한다.
사용: python -I make_slide_rq3.py <knhanes_analysis.parquet> <knhanes_clusters.csv> <그림 폴더>"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

have = {f.name for f in fm.fontManager.ttflist}
plt.rcParams['font.family'] = next((f for f in ['Malgun Gothic', 'AppleGothic', 'NanumGothic'] if f in have), 'DejaVu Sans')
plt.rcParams['axes.unicode_minus'] = False
BG, INK, INK2, MUTED, GRID = '#fcfcfb', '#0b0b0b', '#52514e', '#898781', '#e1e0d9'
plt.rcParams.update({
    'figure.facecolor': BG, 'axes.facecolor': BG, 'savefig.facecolor': BG,
    'axes.edgecolor': '#c3c2b7', 'axes.labelcolor': INK2, 'axes.titlecolor': INK, 'text.color': INK,
    'xtick.color': MUTED, 'ytick.color': MUTED, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.6,
    'axes.spines.top': False, 'axes.spines.right': False, 'font.size': 11, 'axes.titlesize': 12.5,
    'axes.titleweight': 'bold', 'axes.titlelocation': 'left', 'axes.titlepad': 10,
})
ONE = '#2a78d6'
# 유형 색: 지도에서 네 유형이 잘 갈리게 서로 다른 색을 쓴다(dataviz 구별용 색 가운데 청록·파랑·노랑·빨강). 위험이 낮은 유형은 찬색, 높은 유형은 따뜻한 색이다.
# 네 색이 한 그림에 같이 나오므로 모든 쌍을 검사했다: 정상 시각 거리 최소 21.8(기준 15), 적·녹·청 색각이상 최소 10.2(기준 8). 노랑은 바탕 대비가 2.0이라 이름표를 같이 단다.
TYPE_COLOR = {1: '#00b894', 2: '#257de0', 3: '#f2a600', 4: '#ec4647'}
NAME = {1: '젊은 마른형', 2: '근력운동형', 3: '고령 복부형', 4: '중년 비만형'}

parquet, clusters, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])

# ---- 그림 1: K 고르기 (05 4.1절 출력). 칸마다 질문 하나로 읽는다 ----
K = [2, 3, 4, 5, 6, 7, 8]
inertia = [81956.0, 74140.6, 68164.1, 64101.1, 61187.4, 58688.4, 56673.6]
silhouette = [0.147, 0.155, 0.144, 0.133, 0.128, 0.118, 0.115]
seed_min = [0.996, 0.375, 0.983, 0.973, 0.958, 0.948, 0.611]
sub_min = [0.985, 0.981, 0.957, 0.939, 0.571, 0.518, 0.580]
stab = [min(a, b) for a, b in zip(seed_min, sub_min)]   # 시드를 바꾸거나 80%를 다시 뽑았을 때 가장 낮은 ARI
PICK, FAIL = '#0e3d7e', '#c9c8c0'

fig, axes = plt.subplots(1, 3, figsize=(11, 3.15))
for ax in axes:
    ax.axvspan(3.55, 4.45, color='#e8f1fc', zorder=0, linewidth=0)   # K=4 자리
    ax.set_xticks(K, [str(k) for k in K])
    ax.get_xticklabels()[2].set_color(PICK)
    ax.get_xticklabels()[2].set_fontweight('bold')
    ax.set_xlabel('묶음 수 K')
    ax.grid(axis='x', visible=False)
    ax.title.set_fontsize(13.5)

ax = axes[0]
v = [x / 1000 for x in inertia]
ax.plot(K, v, color=ONE, linewidth=2, zorder=2)
ax.scatter(K, v, s=36, color=ONE, edgecolor=BG, linewidth=2, zorder=3)
ax.scatter([4], [v[2]], s=90, color=PICK, edgecolor=BG, linewidth=2, zorder=4)
ax.set_title('① 꺾이는 곳이 있나: 없음')
ax.set_ylabel('묶음 안 흩어짐(천)')
ax.text(8.2, v[0], '늘릴수록\n꾸준히 줄어듦', ha='right', va='top', fontsize=10, color=INK2)

ax = axes[1]
ax.plot(K, silhouette, color=ONE, linewidth=2, zorder=2)
ax.scatter(K, silhouette, s=36, color=ONE, edgecolor=BG, linewidth=2, zorder=3)
ax.scatter([4], [silhouette[2]], s=90, color=PICK, edgecolor=BG, linewidth=2, zorder=4)
ax.axhline(0.25, color=INK2, linestyle=(0, (3, 3)), linewidth=1)
ax.text(8.2, 0.255, '이 위면 뚜렷(기준 0.25)', ha='right', va='bottom', fontsize=10, color=INK2)
ax.set_ylim(0, 0.3)
ax.set_title('② 뚜렷이 나뉘나: 아니오')
ax.set_ylabel('유형끼리 떨어진 정도')

ax = axes[2]
ax.bar(K, stab, width=0.62, color=[PICK if k == 4 else (ONE if s >= 0.7 else FAIL) for k, s in zip(K, stab)],
       edgecolor=BG, linewidth=2, zorder=2)
ax.axhline(0.7, color=INK2, linestyle=(0, (3, 3)), linewidth=1, zorder=3)
ax.text(8.4, 0.72, '기준 0.7', ha='right', va='bottom', fontsize=10, color=INK2)
ax.text(8.4, 1.17, '회색 = 다시 하면 달라짐', ha='right', va='top', fontsize=10, color=INK2)
ax.set_ylim(0, 1.2)
ax.set_title('③ 다시 해도 같나: 2·4·5 예')
ax.set_ylabel('다시 해도 같은 정도(1이면 같음)')
fig.tight_layout(w_pad=2.2)
fig.savefig(out / '05_slide_k_select.png', dpi=200)
plt.close(fig)

# ---- 자료 준비: 05와 같은 학습 자료, 중앙값 채움, 표준화 ----
FEATS = ['age', 'HE_BMI', 'WHtR', 'HE_sbp', 'sit_h', 'sleep_h', 'walk_d', 'str_d', 'drk_f']
L = pd.read_parquet(parquet)
C = pd.read_csv(clusters, encoding='utf-8-sig')[['ID', 'split', 'cluster']]
L = L.merge(C, on='ID', how='inner', validate='one_to_one')
assert len(L) == 15557
tr = L[L.split == 'train'].reset_index(drop=True)
imp = SimpleImputer(strategy='median').fit(tr[FEATS])
Xtr = StandardScaler().fit_transform(imp.transform(tr[FEATS]))
pca = PCA(2, random_state=42).fit(Xtr)
assert np.allclose(pca.explained_variance_ratio_, [0.251, 0.142], atol=0.0005), pca.explained_variance_ratio_
comp = pca.components_.copy()
sign = np.array([np.sign(comp[0, 1]), np.sign(comp[1, 0])])   # 05 그림과 같은 방향: 주성분 1은 BMI +, 주성분 2는 나이 +
Z = pca.transform(Xtr) * sign
ev = pca.explained_variance_ratio_ * 100
rate_tr = tr.groupby('cluster').apply(lambda g: (g.mets.astype(int)).mean() * 100, include_groups=False)
rate_te = L[L.split == 'test'].groupby('cluster').apply(lambda g: (g.mets.astype(int)).mean() * 100, include_groups=False)
assert np.allclose(rate_tr.values, [3.45, 22.61, 37.55, 54.98], atol=0.01), rate_tr.values
print('주성분 적재값(부호 맞춤)\n', pd.DataFrame(comp * sign[:, None], columns=FEATS).round(2))
print('학습 비율', rate_tr.round(2).tolist(), '시험 비율', rate_te.round(2).tolist())
# 슬라이드 ① 아래 줄: K=3의 고위험 묶음이 K=4에서 어디로 갔나(05 4.4절 끝 교차표와 같아야 한다)
k3 = pd.Series(KMeans(3, n_init=10, random_state=42).fit(Xtr).labels_)
k3 = k3.map({old: new + 1 for new, old in enumerate(tr.mets.astype(int).groupby(k3).mean().sort_values().index)})
hi = tr[k3 == 3]
assert len(hi) == 4933 and (hi.cluster == 3).sum() == 2806 and (hi.cluster == 4).sum() == 2121
for c in (3, 4):
    s = hi[hi.cluster == c]
    print(f'K=3 고위험 묶음 → {NAME[c]}: {len(s)}명, 대사증후군 {s.mets.astype(int).mean() * 100:.1f}%, 평균 나이 {s.age.mean():.1f}, BMI {s.HE_BMI.mean():.1f}')

# ---- 그림 2: 주성분 지도. 슬라이드 ②의 표에 쓰는 주성분 1~5의 정보 비율과 적재값도 확인한다 ----
p9 = PCA(9, random_state=42).fit(Xtr)
assert np.allclose(p9.explained_variance_ratio_[:5], [0.251, 0.142, 0.134, 0.119, 0.104], atol=0.0005), p9.explained_variance_ratio_
c9 = p9.components_.copy()
c9 *= np.sign(c9[np.arange(9), np.abs(c9).argmax(axis=1)])[:, None]   # 절댓값이 가장 큰 적재값이 양수가 되게
print('주성분 1~9 정보(%)', (p9.explained_variance_ratio_ * 100).round(1).tolist())
print('주성분 1~5 적재값\n', pd.DataFrame(c9[:5].T, index=FEATS, columns=[f'PC{i + 1}' for i in range(5)]).round(2))
# 05 4.2절 출력: 주성분 수, 누적 설명 분산(%), K=4로 다시 나눈 결과와 원래 K-평균의 ARI
PCA_ARI = [(2, 39.4, 0.371), (3, 52.8, 0.752), (5, 75.1, 0.831)]
for nc, _, ari05 in PCA_ARI:   # 참고로 다시 계산한다. 행 순서와 패키지 판이 달라 05와 조금 다를 수 있다
    lab = KMeans(4, n_init=10, random_state=42).fit_predict(PCA(nc, random_state=42).fit_transform(Xtr))
    print(f'주성분 {nc}개 다시 나눈 ARI: 다시 계산 {adjusted_rand_score(tr.cluster, lab):.3f}, 05 출력 {ari05}')

fig, ax = plt.subplots(figsize=(7.4, 4.5))
rng = np.random.default_rng(42)
pick = rng.choice(len(tr), 4000, replace=False)   # 점이 겹쳐 뭉개지지 않게 4,000명만 그린다
ax.scatter(Z[pick, 0], Z[pick, 1], s=7, c=[TYPE_COLOR[c] for c in tr.cluster.values[pick]], alpha=0.75, linewidth=0, zorder=2)
LABEL_AT = {1: (-3.3, -2.7), 2: (-2.4, 2.9), 3: (2.9, 2.9), 4: (3.4, -3.1)}   # 이름표는 점구름 바깥에 두고 중심과 선으로 잇는다
for c in (1, 2, 3, 4):
    m = Z[tr.cluster.values == c].mean(axis=0)
    ax.scatter([m[0]], [m[1]], s=70, color=TYPE_COLOR[c], edgecolor='white', linewidth=2, zorder=6)
    ax.annotate(NAME[c], m, LABEL_AT[c], ha='center', va='center', fontsize=11, fontweight='bold', color=INK, zorder=7,
                bbox=dict(boxstyle='round,pad=0.35', facecolor='white', edgecolor=TYPE_COLOR[c], linewidth=1.8),
                arrowprops=dict(arrowstyle='-', color=INK2, linewidth=1, shrinkA=0, shrinkB=4))
ax.set_title('주성분 지도: 유형 간 경계가 겹침(실루엣 0.14)')
ax.set_xlabel(f'주성분 1 (정보의 {ev[0]:.0f}%): 오른쪽일수록 허리·체격·혈압이 큼')
ax.set_ylabel(f'주성분 2 ({ev[1]:.0f}%): 위쪽일수록 나이 많음')
ax.set_ylim(-4.9, 3.9)
ax.text(0.99, 0.02, '점: 학습 자료에서 4,000명을 뽑아 그림. 큰 점: 유형 중심', transform=ax.transAxes, ha='right', fontsize=9, color=MUTED)
fig.tight_layout()
fig.savefig(out / '05_slide_pca.png', dpi=200)
plt.close(fig)

# ---- 그림 3: 유형별 대사증후군 비율 ----
fig, bx = plt.subplots(figsize=(6, 3.7))
ys = [3, 2, 1, 0]
for y, c in zip(ys, (1, 2, 3, 4)):
    bx.barh(y, rate_tr[c], height=0.6, color=TYPE_COLOR[c], edgecolor=BG, linewidth=2)
    bx.text(rate_tr[c] + 1.2, y, f'{rate_tr[c]:.0f}%', va='center', fontsize=13, fontweight='bold', color=INK)
bx.set_yticks(ys, [NAME[c] for c in (1, 2, 3, 4)], fontsize=12, color=INK)
bx.tick_params(axis='y', length=0)
bx.set_xlim(0, 65)
bx.set_xlabel('대사증후군 비율(%, 학습 자료)')
bx.grid(axis='y', visible=False)
bx.set_axisbelow(True)
bx.text(64, 3.0, f'시험 자료도\n{rate_te.min():.0f}~{rate_te.max():.0f}%로 거의 같음', ha='right', va='center', fontsize=10, color=INK2)
fig.tight_layout()
fig.savefig(out / '05_slide_prev.png', dpi=200)
print('saved', out / '05_slide_k_select.png', out / '05_slide_pca.png', out / '05_slide_prev.png')
