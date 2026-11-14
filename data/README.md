# data

이 폴더의 자료는 저장소에 올리지 않는다(README.md "자료 받기" 참고). 노트북을 실행하면 아래 파일이 생긴다.

| 경로 | 만드는 곳 | 내용 |
|---|---|---|
| `knhanes/` | 직접 넣음 | 국민건강영양조사 2022-2024 기본DB zip과 풀어 둔 sas7bdat |
| `nhis/nhis_{연도}.parquet` | 01 | 공단 건강검진 표본 2009-2020, 열 이름·코드를 맞춘 판 |
| `nhanes/` | 01 | NHANES 원본 XPT와 주기별 합본 |
| `knhanes_mets.parquet`, `nhanes_mets.parquet` | 01 | 대사증후군 분석용으로 정리한 표 |
| `knhanes_eda.parquet` | 04 | 국민건강영양조사 탐색용 변수(84개) |
| `nhis_year_summary.csv`, `quality_*.csv`, `prelim_*.csv` | 01, 02 | 연도별 요약과 품질 진단 결과 |
