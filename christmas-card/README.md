# 연말 감사 카드 (christmas-card)

정무경보험대리점에서 고객·지인에게 보내는 2026년 연말 감사 웹카드입니다.
`https://jungmookyung.github.io/family/christmas-card/`

## 받는 분 이름 넣기

주소 끝에 `?to=이름`을 붙이면 카드 제목이 `홍길동 님께 드리는 연말 감사 카드`로 바뀝니다.

- 기본: <https://jungmookyung.github.io/family/christmas-card/>
- 이름 넣기: <https://jungmookyung.github.io/family/christmas-card/?to=홍길동>

카드에는 버튼이나 이름 입력 도구가 없습니다. 이름이 들어간 링크가 필요하면 위 주소의 `?to=` 뒤에 이름만 바꿔 쓰면 됩니다.

## 구성

| 파일 | 설명 |
| --- | --- |
| `index.html` | 카드 본문 (HTML·CSS·JS 한 파일) |
| `village-bg.jpg` | 배경 이미지 (유화풍 크리스마스 마을, 1280×720) |
| `bgm.m4a` | 배경음악 (첫 터치 또는 우측 상단 버튼으로 재생) |

## 기능

- 눈 내리는 Canvas 애니메이션 + 골드 보케·반짝임 (모션 최소화 설정 시 정지)
- `?to=` 이름 표시, 이름 정리(끝의 "님" 제거, 20자 제한)
- 카드 본문만 표시 (전화·링크 복사·공유 버튼과 이름 링크 도구는 2026-12-03 제거)
- 우측 상단 배경음악 켜기/끄기 버튼
- 모바일 세로·PC 넓은 화면 반응형
