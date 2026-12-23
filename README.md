# 로또 6/45 역대 출현 빈도 통계

한국어 반응형 정적 웹사이트입니다. `data/draws.csv`의 모든 회차를 읽어 본 번호 6개와 보너스 번호를 별도로 집계합니다.

## 포함 기능
- 본 번호 출현 TOP 6 및 보너스 번호 최다 출현 1개
- 본 번호/보너스 번호 TOP 10
- 1~45번 전체 번호별 출현 횟수
- 모바일 반응형 레이아웃
- GitHub Actions로 주기적 데이터 갱신
- 블로그 iframe 삽입 지원

## GitHub Pages 배포
1. GitHub에서 새 Public 저장소를 만들고 이 폴더의 파일을 업로드합니다.
2. 저장소 Settings → Pages → Build and deployment에서 `GitHub Actions`를 선택합니다.
3. Actions 탭에서 `Update lotto data`를 한 번 실행합니다.
4. 배포가 끝나면 `https://사용자아이디.github.io/저장소이름/`에서 확인합니다.

## 자동 갱신
`.github/workflows/update.yml`은 매주 토요일/일요일에 실행되며, 동행복권 공개 조회 API의 최신 회차를 확인합니다. API 구조가 변경되면 자동 갱신이 실패할 수 있으므로 Actions 실행 로그를 확인해야 합니다. 최초 CSV는 공개된 회차별 누적 자료를 기반으로 준비하고, 이후 신규 회차를 추가합니다.

## 블로그 삽입
아래 코드에서 주소를 실제 GitHub Pages 주소로 바꿔 HTML 편집기에 넣으세요.

```html
<iframe src="https://사용자아이디.github.io/저장소이름/" width="100%" height="1100" style="border:0;border-radius:16px" loading="lazy"></iframe>
```

## 통계 해석 주의
과거 출현 빈도는 미래 추첨 결과를 예측하지 않습니다. 모든 추첨은 독립 사건이며 모든 6개 번호 조합의 확률은 동일합니다.

## 데이터 출처
동행복권 공개 당첨결과. 초기 누적 CSV의 공개 사본은 https://github.com/asdfry/lotto645-recommender 에서 확인할 수 있습니다. 최신 데이터는 동행복권 조회 API를 통해 갱신하도록 구성되어 있습니다.
