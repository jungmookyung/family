# 내 자산 대시보드 (asset-dashboard)

순자산 · 보유 포트폴리오 · 고정 구독 지출을 한 장으로 보는 정적 PWA.
데이터는 전부 브라우저 `localStorage` 에 저장되며 서버로 나가지 않는다.

- 라이브: https://jungmookyung.github.io/family/asset-dashboard/
- 설치: 폰(안드로이드 Chrome)에서 위 주소를 열고 ⋮ → **앱 설치**(또는 홈 화면에 추가).

## 구성

| 파일 | 역할 |
| --- | --- |
| `index.html` | 화면 + 로직 전체(단일 파일, 외부 CDN 없음) |
| `manifest.json` | PWA 이름·색·아이콘·standalone 설정 |
| `sw.js` | 네트워크 우선 → 캐시 폴백 서비스 워커 (껍데기만 캐시) |
| `icons/` | 192 / 512 / maskable-512 아이콘 |
| `gen_icons.py` | 아이콘 생성 스크립트 (Pillow) |

## 수정 메모

- 아이콘을 바꾸려면 `python3 gen_icons.py` 실행 후 생성된 PNG를 커밋한다.
- 화면을 고치면 `sw.js` 의 `CACHE` 이름을 올려서 폰에 있는 옛 껍데기를 갱신한다.
- 설치한 앱에서는 `prompt:` 채팅 링크가 열리지 않으므로, "캡처 업데이트"·"올리기"
  버튼은 안내 토스트를 띄운다(캡처 후 Pickle 채팅에 올리면 반영).
- 샘플 데이터는 `DEFAULT_ASSETS` / `DEFAULT_SNAPS` / `DEFAULT_SUBS` 에 있고,
  앱에서 "샘플 비우기"를 누르면 `meta:cleared=1` 로 지워진다.
