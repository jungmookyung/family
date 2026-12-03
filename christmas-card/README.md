# 연말 감사 카드 (christmas-card)

정무경보험대리점에서 고객·지인에게 보내는 2026년 연말 감사 웹카드입니다.
`https://jungmookyung.github.io/family/christmas-card/`

## 받는 분 이름 넣기

주소 끝에 `?to=이름`을 붙이면 카드 제목이 `홍길동 님께 드리는 연말 감사 카드`로 바뀝니다.

- 기본: <https://jungmookyung.github.io/family/christmas-card/>
- 이름 넣기: <https://jungmookyung.github.io/family/christmas-card/?to=홍길동>

카드 하단의 **받는 분 이름 넣어 링크 만들기**를 누르면 이름을 입력해 링크를 바로 만들고 복사할 수 있습니다.

## 구성

| 파일 | 설명 |
| --- | --- |
| `index.html` | 카드 본문 (HTML·CSS·JS 한 파일) |
| `village-bg.jpg` | 배경 이미지 (유화풍 크리스마스 마을, 1280×720) |
| `bgm.m4a` | 배경음악 (첫 터치 또는 우측 상단 버튼으로 재생) |

## 기능

- 눈 내리는 Canvas 애니메이션 + 골드 보케·반짝임 (모션 최소화 설정 시 정지)
- `?to=` 이름 표시, 이름 정리(끝의 "님" 제거, 20자 제한)
- 전화 걸기(`tel:01031873405`), 링크 복사, 공유하기(모바일 공유 시트)
- 접이식 "이름 바꿔 링크 만들기" 도구
- 모바일 세로·PC 넓은 화면 반응형
