# 프리랜서 세금노트

https://wpalstn-hub.github.io

프리랜서 3.3% 환급 계산기와 세금 안내 글을 담은 정적 사이트입니다.

## 구조
- 저장소 루트: 배포되는 사이트 (GitHub Pages가 main 브랜치를 그대로 서비스)
- `tools/site_src/`: 계산기 페이지 원본 (`{{SITE_URL}}` 자리표시자 포함)
- `tools/content/`: 안내 글 마크다운 원본
- `tools/build_site.py`: 원본으로 사이트를 다시 만드는 스크립트

## 다시 빌드하기
```bash
pip install markdown
python3 tools/build_site.py tools/site_src tools/content /tmp/site-out https://wpalstn-hub.github.io
cp -r /tmp/site-out/. .
```

계산 공식은 `calc.js`에 있으며 종합소득세 기본세율(소득세법 제55조, 2023년 귀속분 이후)을 씁니다. 참고용 추정이며 세무 자문이 아닙니다.
