# data

이 폴더의 자료는 저장소에 올리지 않는다(README.md "자료 받기" 참고). 노트북을 실행하면 아래 파일이 생긴다.

| 경로 | 만드는 곳 | 내용 |
|---|---|---|
| `knhanes/` | 직접 넣음 | 국민건강영양조사 2022-2024 기본DB zip과 풀어 둔 sas7bdat |
| `knhanes/guide/` | 직접 넣음 | 국민건강영양조사 제9기(2022-2024) 원시자료 이용지침서 PDF(코드값 확인용, 노트북은 읽지 않음) |
| `nhis/nhis_{연도}.parquet` | 01 | 공단 건강검진 표본 2009-2020, 열 이름·코드를 맞춘 판 |
| `nhanes/` | 01 | NHANES 원본 XPT와 주기별 합본 |
| `knhanes_mets.parquet`, `nhanes_mets.parquet` | 01 | 대사증후군 분석용으로 정리한 표 |
| `knhanes_eda.parquet` | 04 | 국민건강영양조사 탐색용 변수(96개) |
| `knhanes_analysis.parquet` | 04 | 19세 이상 비임신, 공복 8시간 이상, 5개 기준·복약 응답이 있는 15,557명과 파생 변수(134열) |
| `nhis_year_summary.csv`, `quality_*.csv`, `prelim_*.csv` | 01, 02, 04 | 연도별 요약과 품질 진단 결과 |
| `modeling/knhanes_split.csv` | 05 | ID별 학습·테스트 분할(70:30, 대사증후군 층화, 시드 42). 모델링도 이 분할을 쓴다 |
| `modeling/knhanes_clusters.csv` | 05 | ID별 K-평균 군집 번호와 이름(K=4, 학습 70%로 맞춤) |
| `results/rq1/rq1_tests.csv`, `results/rq1/rq1_adjusted.csv` | 05 | RQ1 검정 결과와 나이·성별 보정 결과 |
| `results/rq1/rq1_design.csv`, `results/rq1/rq1_design_adjusted.csv` | 05 | 층·집락·가중치를 반영한 RQ1 결과 |
| `results/rq3/cluster_profile.csv`, `results/rq3/rq3_design.csv` | 05 | 군집 프로필, 층·집락·가중치를 반영한 RQ3 결과 |

`modeling/`의 두 파일은 ID가 있는 개인 단위 자료다. `results/`의 표는 집계라 보고서에 그대로 쓸 수 있다.
