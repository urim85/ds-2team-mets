# 06_모델링.ipynb에 붙여 넣을 셀 (보고서 5.1 "BMI 정상·복부비만 보조 규칙"의 근거)
# 넣을 곳: 4.4절 집단별 오차 셀(segments, body_shape 표) 바로 뒤에 코드 셀을 하나 만들어 아래를 붙여 넣는다.
# 06 앞부분이 만든 TEST, yte, TEST_PROBS, LINEAR_NAME, BEST_NAME, top_mask, OUT, hashlib, np, pd를 쓴다.
# 운영 로지스틱(Logistic_waist)에서 나와야 할 값(12.06 로컬 재현으로 확인):
#   위 30%                    1,401명 선택, 952명 발견
#   위 30% + 보조 규칙        1,697명 선택, 1,007명 발견 (296명 더 검사, 55명 더 발견)
#   같은 인원을 점수 순으로   1,697명 선택, 1,066명 발견 (296명 더 검사, 114명 더 발견)
# 랜덤포레스트 줄도 함께 나온다. 출력은 집계 값이고 사람별 행은 없다.
# --- 아래부터 셀에 붙여 넣는다 ---

# 4.4.2 BMI 정상·복부비만 보조 규칙
# 위 30%에 "BMI 23 미만이면서 허리-키 비 0.5 이상"인 사람을 더하면 몇 명을 더 검사하고 몇 명을 더 찾는가?
# 같은 인원을 점수 순으로 더 고를 때와 비교한다. 정답은 평가에만 쓴다.
def top_k(scores, ids, k):
    s = np.asarray(scores, dtype=float)
    tie = np.array([hashlib.sha256(str(x).encode()).hexdigest() for x in ids])
    mask = np.zeros(len(s), dtype=bool)
    mask[np.lexsort((tie, -s))[:k]] = True
    return mask

lean_belly = (TEST.HE_BMI.lt(23) & TEST.WHtR.ge(0.5)).to_numpy()
rows = []
for name in dict.fromkeys([LINEAR_NAME, BEST_NAME]):
    score = TEST_PROBS[name]
    base = top_mask(score, TEST.ID)
    plus_rule = base | lean_belly
    same_size = top_k(score, TEST.ID, int(plus_rule.sum()))
    for label, mask in [('위 30%', base), ('위 30% + 보조 규칙', plus_rule), ('같은 인원을 점수 순으로', same_size)]:
        rows.append({'model': name, 'rule': label, 'selected_n': int(mask.sum()),
                     'found': int(yte[mask].sum()), 'recall': yte[mask].sum() / yte.sum(),
                     'lean_belly_recall': yte[mask & lean_belly].sum() / yte[lean_belly].sum()})
lean_rule = pd.DataFrame(rows)
display(lean_rule.round(3))
lean_rule.to_csv(OUT / 'lean_belly_rule.csv', index=False, encoding='utf-8-sig')
