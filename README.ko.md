# YouTube Monitoring Add-on

> **안내 — HACS 통합(`ha_youtube_kit`)으로 이전되었습니다**
>
> 이 애드온의 모든 기능은 별도 애드온 없이 동작하는 HACS 통합 **[YouTube Watch Kit (`redchupa/ha_youtube_kit`)](https://github.com/redchupa/ha_youtube_kit)**으로 이전되었습니다.
> 이 애드온 저장소는 기존 사용자가 문제없이 계속 사용할 수 있도록 공개(Public) 상태로 유지되지만, 앞으로 추가 기능 업데이트나 패치는 진행하지 않습니다.
> 신규 설치나 HACS 전환을 원하시면 HACS에서 **YouTube Watch Kit**을 검색해 설치해 주세요. 기존 `yt_history.json` 시청 기록도 패널에서 그대로 불러올 수 있습니다.

[English](README.md) | **한국어**

[![Home Assistant에 앱 저장소 추가](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fredchupa%2Fyoutube_monitoring_addon)

**독립형** Home Assistant Add-on. YouTube 쿠키만으로 시청 기록을 **일별/월별**로 조회합니다.

부모의 유튜브 계정으로 유튜브 영상을 많이 보는 아이들이 올바르게 시청하고 있는지 확인하고 싶은 마음에 개발하였습니다.  
유튜브 계정에 로그인 해서 쿠키 정보를 다운로드 해야 하므로, 유튜브 계정의 패스워드를 알고 있어야 해당 에드온을 사용할 수 있습니다.

**행복한 스마트홈 되세요.**

---

## 스크린샷

실제 시청 기록이 아닌 데모 데이터로 찍은 화면입니다.

| 일별 시청 기록 | 구독 채널 |
|:---:|:---:|
| <img src="https://raw.githubusercontent.com/redchupa/youtube_monitoring_addon/main/images/screenshots/daily-ko.png" alt="일별 시청 기록" width="100%"> | <img src="https://raw.githubusercontent.com/redchupa/youtube_monitoring_addon/main/images/screenshots/subscriptions-ko.png" alt="구독 채널" width="100%"> |

## 주요 특징

- **쿠키 기반**: YouTube 시청 기록 페이지 직접 조회 (갱신 간격 기본 60초)
- **쿠키 자동 갱신**: 응답 쿠키 자동 저장 + 약 10분마다 Google 쿠키 회전으로 로그인 유지, 만료 시 자동 복구 시도 후 HA 알림 표시
- **모든 채널 수집**: 한 구글 계정의 본채널과 브랜드 채널 시청 기록·구독을 합쳐서 수집 (`scan_all_channels`, 기본 켜짐)
- **누적 저장**: video_id 변경 시 `/data/yt_history.json`에 저장 (5분 내 중복 방지). **Shorts는 기록하지 않음**
- **일별 기록**: 날짜별 그룹핑, 접기/펼치기
- **월별 통계**: **달력 뷰** — 월 선택 후 일별 시청 개수 표시, 날짜 클릭 시 해당일 영상 목록. 통계는 Shorts 제외
- **구독 채널**: 구독 중인 채널 **썸네일, 구독자 수, @핸들**, 이름순(한글→영어→특수문자) / **구독자 순** 정렬 버튼
- **월별 구독 변경**: 신규 구독/구독 취소 채널 월별 추적
- **추천 영상**: YouTube 메인 페이지 추천 영상 최대 3개 (갱신 간격 설정 가능, 수동 새로고침 10분 쿨다운)
- **웹 UI (한영 전환 지원)**: 브라우저 언어 자동 감지 + 헤더 **EN / 한국어** 전환 버튼, **쿠키 업데이트** 버튼 제공
- **Ingress**: HA 사이드바에 **YouTube Watch History** 패널로 표시 (일반 사용자 노출 허용)
- **MQTT Discovery 센서** (선택): 최근 시청 영상, 추천 영상, 쿠키 유효성 센서 자동 등록
- **실시간 푸시** (선택): `POST /api/ingest`로 브라우저 확장/유저스크립트에서 즉시 기록 (Shorts URL은 스킵)

### 왜 쿠키 방식인가?

YouTube Data API v3는 **실제 시청 기록 접근을 완벽하게 제공하지 않습니다**.

쿠키 방식의 장점:
- YouTube 시청 기록 페이지에 직접 접근
- 가장 최근 본 영상 정보를 정확하게 가져오기
- API 할당량 제한 없음

> **참고**: 기존 컴포넌트는 HA WebSocket으로 실시간 entity를 구독했기 때문에 즉시 반영됐습니다. 에드온은 쿠키로 YouTube history 페이지를 폴링하므로, YouTube 서버 갱신 지연(수 분)이 있을 수 있습니다. **실시간 기록**이 필요하면 `POST /api/ingest` + 유저스크립트를 사용하세요.

---

## 설치 요구사항

- Home Assistant **Supervisor** (에드온 지원 환경)
- YouTube 계정 쿠키 파일

---

## 빠른 시작 가이드

### 단계 1: 저장소 추가 및 에드온 설치

상단의 **Home Assistant에 앱 저장소 추가** 버튼을 누르거나 아래 순서로 직접 추가합니다.

1. **설정** → **애드온** → **애드온 스토어** → 우측 상단 **⋮** → **저장소**
2. 저장소 URL 추가:
   ```text
   https://github.com/redchupa/youtube_monitoring_addon
   ```
3. **애드온 스토어**에서 "YouTube Monitoring" 검색 후 설치
4. 에드온 **시작** 클릭

---

### 단계 2: 쿠키 내보내기

#### Chrome 사용자 (권장)

1. **확장 프로그램 설치**
   - Chrome 웹 스토어에서 [Get cookies.txt LOCALLY](https://chrome.google.com/webstore/detail/get-cookiestxt-locally/cclelndahbckbenkjhflpdbgdldlbecc) 설치
   - 확장 프로그램 관리에서 "시크릿 모드에서 허용" 활성화

2. **시크릿 모드에서 YouTube 로그인**
   - 시크릿 창을 열고 [YouTube.com](https://youtube.com) 접속
   - YouTube 계정으로 로그인

3. **쿠키 내보내기 후 시크릿 창 바로 닫기**
   - 확장 프로그램 아이콘 클릭 → **Export** 버튼 클릭하여 `youtube.com_cookies.txt` 다운로드
   - **시크릿 창을 바로 닫기** (같은 로그인 세션을 브라우저가 계속 쓰면 쿠키가 빨리 무효화됩니다)

#### Firefox 사용자

동일한 방식으로 사생활 보호 창에서 "cookies.txt" 확장 프로그램을 사용하여 내보내기

---

### 단계 3: 쿠키 등록

#### 방법 A: 웹 UI에서 직접 등록 (권장)

1. **설정** → **애드온** → YouTube Monitoring → **웹 UI 열기** (또는 사이드바 **YouTube Watch History**)
2. 오른쪽 위 **쿠키 업데이트** 버튼 클릭
3. 다운로드한 `.txt` 파일 선택(또는 내용 붙여넣기) → **저장 및 확인**

#### 방법 B: `/config` 폴더에 직접 업로드

파일 이름을 `youtube_cookies.txt`로 변경한 뒤 Home Assistant의 `/config` 폴더에 업로드합니다.

- **File Editor 애드온**: 좌측 폴더 아이콘 → "Upload file" → `youtube_cookies.txt` 업로드
- **Samba/SMB**: Windows 탐색기에서 `\\homeassistant\config` 접속 후 파일 복사
- **SSH**:
  ```bash
  scp youtube_cookies.txt root@homeassistant:/config/
  ```

---

### 단계 4: 설정

| 항목 | 설명 | 기본값 |
|------|------|--------|
| `cookies_path` | 쿠키 파일 경로 | `/config/youtube_cookies.txt` |
| `scan_interval` | 시청 기록/구독 갱신 간격(초) | `60` |
| `port` | 컨테이너 안 서버 포트 (밖에 여는 포트는 구성 → 네트워크, 기본 `28765`) | `8765` |
| `web_password` | 네트워크 포트 직접 접속 비밀번호 (8자 이상). 비우면 직접 접속 꺼짐 | `""` |
| `duplicate_minutes` | 같은 영상 재감지 무시(분) | `5` |
| `fetch_recommended` | 추천 영상 조회 여부 | `true` |
| `scan_interval_recommended` | 추천 영상 갱신 간격(초) | `1800` |
| `timezone` | 로그 및 시청 기록 날짜용 타임존 | `Asia/Seoul` |
| `notify_cookie_invalid` | 쿠키 만료·자동 복구 실패 시 HA 알림 표시 | `true` |
| `scan_all_channels` | 계정의 모든 채널(본채널+브랜드 채널) 시청 기록·구독 수집 | `true` |

---

## 사이드바 패널

에드온은 Ingress를 지원하며, 사이드바에 **YouTube Watch History** 패널로 표시됩니다. 웹 UI 오른쪽 위 버튼으로 **한국어 / English**를 언제든 전환할 수 있습니다.

---

## API 사용

### GET /api/history
날짜별 기록, 월별 통계, 구독 채널, 월별 구독 변경, 추천 영상, 실시간 조회 데이터 반환

### GET /api/stats
월별 통계만 반환 (Shorts 제외)

### GET /api/health
상태 확인 (`cookies_valid`, `cookie_problem`, `cookie_maintenance` 포함)

### POST /api/cookies
웹 UI(Ingress)에서 새 쿠키 업로드 및 즉시 로그인 검증

### POST /api/refresh/recommended
추천 영상 수동 새로고침 (10분 쿨다운). 웹 UI "새로고침" 버튼에서 호출.

### POST /api/ingest (실시간 기록)
브라우저 확장/유저스크립트에서 현재 시청 중인 영상을 **즉시** 기록합니다. (쿠키 폴링보다 빠름)

```json
POST /api/ingest
Content-Type: application/json

{"video_id": "dQw4w9WgXcQ", "title": "영상 제목", "channel": "채널명", "duration": "3:45"}
```

- `video_id` 필수, 나머지 선택
- 5분 내 같은 영상은 중복 저장 안 함

**실시간 기록 (유저스크립트)**: Tampermonkey 등으로 `youtube_monitoring/docs/userscript.example.js`를 설치하고, `INGEST_URL`을 에드온 Ingress 주소로 수정하면 YouTube 시청 시 즉시 기록됩니다.

---

## REST 센서 연동 (선택)

```yaml
rest:
  - resource: http://localhost:28765/api/history
    authentication: basic
    username: ha
    password: !secret youtube_monitoring_web_password  # 앱 구성의 web_password
    scan_interval: 60
    sensor:
      - name: "YouTube Monitoring 누적"
        unique_id: "youtube_monitoring_accumulated"
        value_template: "{{ value_json.monthly_stats | default({}) | length }}"
```

---

## 로컬 테스트

```powershell
cd youtube_monitoring
$env:COOKIES_PATH = "C:\path\to\youtube_cookies.txt"
python main.py
```

브라우저: `http://localhost:8765`

---

## 쿠키 보안

쿠키는 **민감한 개인 정보**입니다. 다음 사항을 반드시 준수하세요:

```bash
# SSH 접속 후 실행
chmod 600 /config/youtube_cookies.txt
```

- 쿠키 파일을 공개 저장소(GitHub 등)에 업로드하지 않기
- `.gitignore`에 `youtube_cookies.txt` 추가하기
- 의심스러운 활동 발견 시 즉시 YouTube 비밀번호 변경

---

## 문제 해결

### 쿠키가 유효하지 않다고 나와요

**가능한 원인**:
- 쿠키 파일 경로 오류 또는 쿠키 만료
- YouTube에서 로그아웃됨 또는 시크릿 창이 아닌 일반 브라우저 창에서 쿠키를 내보낸 경우

**해결 방법**:
1. 시크릿 창에서 YouTube 로그인 → **Get cookies.txt LOCALLY**로 쿠키 내보내기 → 시크릿 창 바로 닫기
2. 웹 UI 오른쪽 위 **쿠키 업데이트** 버튼으로 새 쿠키 등록

### 시청 기록이 바로 반영되지 않아요

쿠키 폴링 방식이라 YouTube 서버 갱신 지연(수 분)이 있을 수 있습니다. **실시간 기록**이 필요하면 `POST /api/ingest`와 유저스크립트를 사용하세요.

### 429 에러(서버 문제)가 발생해요

YouTube rate limit입니다. `scan_interval`을 120초 이상으로 늘려보세요. 스마트폰과 동시 접속 시 `fetch_recommended`를 `false`로 설정해 보세요.

### 쿠키 만료 시 통계 데이터는?

**유지됩니다.** 시청 기록·구독 변경은 `/data/`에 JSON 파일로 저장되며, 쿠키와 무관합니다. 쿠키를 새로 설정하면 기존 데이터 위에 계속 누적됩니다.

---

## 면책 조항

- 이 에드온은 **비공식** 프로젝트이며, Google/YouTube와 제휴·연관되어 있지 않습니다.
- YouTube 서비스 이용 약관 및 쿠키 사용에 대한 책임은 사용자에게 있습니다.
- 쿠키 파일은 민감한 인증 정보를 포함하므로, 안전하게 보관하고 제3자와 공유하지 마세요.
- 이 소프트웨어는 "있는 그대로" 제공되며, 작동 보증이나 특정 목적에의 적합성을 보장하지 않습니다.

---

## FAQ

**Q: 시청 기록이 바로 반영되지 않아요**  
A: 쿠키 폴링 방식이라 YouTube 서버 갱신 지연(수 분)이 있을 수 있습니다. **실시간 기록**이 필요하면 `POST /api/ingest`와 유저스크립트(`youtube_monitoring/docs/userscript.example.js`)를 사용하세요.

**Q: 쿠키 갱신 주기는?**  
A: v1.5.4부터 에드온이 약 10분마다 쿠키를 자동 회전·저장하므로 시크릿 창에서 내보낸 뒤 창을 닫았다면 오래 유지됩니다. 만료 알림이 뜨면 웹 UI의 **쿠키 업데이트**로 다시 넣어 주세요.

**Q: Shorts와 일반 동영상이 구분되나요? / Shorts도 기록되나요?**  
A: v1.4.8부터 **Shorts는 기록하지 않으며**, 일별/월별 기록·통계에서도 제외됩니다.

**Q: Home Assistant 공식 애드온인가요?**  
A: 아니요. 커뮤니티에서 만든 독립형 에드온이며, Home Assistant 공식 저장소에는 포함되어 있지 않습니다.

**Q: 가족 계정으로 여러 명이 공유하는 유튜브 계정을 사용 시에는?**  
A: 가장 최근에 유튜브 시청한 기록으로 누적됩니다. (`scan_all_channels`가 켜져 있으면 본채널과 브랜드 채널 기록을 모두 합쳐서 수집합니다.)

---

## 기여 및 버그 리포트

버그 제보, 기능 제안, Pull Request를 환영합니다.  
[GitHub Issues](https://github.com/redchupa/youtube_monitoring_addon/issues)에 다음 정보와 함께 남겨 주세요:
- Home Assistant 버전
- 에드온 버전
- 오류 로그 및 재현 방법

---

## 기술 세부사항

- **Home Assistant**: Supervisor 지원 환경
- **아키텍처**: `armhf`, `armv7`, `aarch64`, `amd64`, `i386`
- **의존성**: `requests`, `paho-mqtt`

---

## 라이선스

[RSAL-1.0](LICENSE)

---

## 후원

이 애드온이 유용하셨다면 커피 한 잔 후원 부탁드립니다!

<table>
  <tr>
    <td align="center">
      <b>Toss (토스)</b><br>
      <img src="https://raw.githubusercontent.com/redchupa/youtube_monitoring_addon/main/images/toss-donation.png" width="200" alt="Toss 후원하기">
    </td>
    <td align="center">
      <b>PayPal</b><br>
      <img src="https://raw.githubusercontent.com/redchupa/youtube_monitoring_addon/main/images/paypal-donation.png" width="200" alt="PayPal 후원하기">
    </td>
  </tr>
</table>

---

**즐거운 스마트홈 되세요!**

<!-- ai-policy:start -->
## 🛡️ AI 사용 및 서버 보호 정책

이 저장소의 코드는 **YouTube / Google** 서버에 부담을 주지 않도록 요청 간격·대기·쿨다운 같은 **서버 보호 로직**을 포함하고 있습니다.
코드를 일부만 가져가거나 AI 도구로 재작성하더라도 이 로직을 제거·우회·단축하는 것은 허용되지 않습니다.
AI 코딩 도구와 에이전트는 [AGENTS.md](AGENTS.md)의 규칙을 따라야 합니다. 재사용 조건은 [LICENSE](LICENSE)(RSAL-1.0: 비상업 사용, 서버 보호 로직 유지 의무, AI 학습 금지)를 확인하세요.
<!-- ai-policy:end -->
