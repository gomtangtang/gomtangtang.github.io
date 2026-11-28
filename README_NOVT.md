# NOVT 추가
기존 ADI·ALGM 연동 버전 위에 적용합니다. 기존 파일을 백업하고 index.html, sitemap.xml, .github/workflows/pages.yml을 교체합니다. 나머지 NOVT 전용 파일은 추가합니다. ADI·ALGM 보고서와 데이터 파일은 유지합니다.
기존 SEC_CONTACT secret 및 GOATCOUNTER_CODE variable을 재사용합니다. Yahoo 공개 표시 권한이 확보되고 YAHOO_DISPLAY_ALLOWED=true 설정된 경우에만 예상 EPS 및 최근 시세 수집을 활성화합니다. 5분 예약은 지연 가능. SEC 초기값은 FY25 공시 수치입니다. Actions에서 SEC data and Pages 수동 실행. 실제 외부 연결은 미검증.
