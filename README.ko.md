# App Pitfalls

**내 앱에 별점 1점이 달린다면 어디에서 막혔을까?**

Codex, Claude Code, Cursor 같은 도구에서 한 번 물어보세요. 앱에서 막히기 쉬운 지점 세 곳을 코드까지 따라가고, **지금 쓰는 터미널이나 데스크톱 대화창**에 결과를 보여 줍니다. 리뷰가 있다면 사용자들이 자주 겪는 문제부터 살펴볼 수 있어요.

[English](README.md) · [문제 유형 53개](skills/app-pitfalls/references/index.md) · [자료 집계 방법](METHOD.md)

> **1. 최신 버전인데 업데이트 화면에서 빠져나올 수 없어요.**
>
> [src/update/versionGate.ts:10](skills/app-pitfalls/evals/checkup-finds-planted-gaps/files/dailybite/src/update/versionGate.ts#L10)에서 버전을 문자열로 비교합니다. 이 방식에서는 `1.10`이 `1.9`보다 작습니다.
>
> **재현**　최소 버전을 `1.9`로 설정하고 `1.10`을 실행하세요.
>
> **정상**　업데이트 화면을 건너뛰고 앱이 열려야 합니다. 버전을 숫자 단위로 비교하고 이 조합을 회귀 테스트에 넣으세요.

가상 주문 앱 DailyBite를 점검한 예입니다. 이어서 **“1번만 테스트 코드로 만들어 줘”**라고 요청할 수 있습니다.

## 내 앱에서 바로 써 보기

### 코드를 열어 둔 개발 도구에서

앱 프로젝트 폴더에서 [skills CLI](https://github.com/vercel-labs/skills)로 한 번 설치합니다. 쓸 도구를 선택하고 새 대화를 여세요. 여러 도구를 한 번에 선택해도 됩니다.

```sh
npx skills add haechan1103/app-pitfalls --skill app-pitfalls
```

| 사용하는 도구 | 대화창에서 이렇게 시작하세요 |
|---|---|
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `$app-pitfalls 이 앱에 별점 1점이 달릴 만한 문제 3개를 찾아줘. 코드 위치와 재현 방법을 보여 줘. 수정은 하지 마.` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `/app-pitfalls 결제 직후 앱이 종료되면 주문이 사라지는지 코드로 확인해 줘.` |
| [Cursor](https://cursor.com/docs/context/skills) · [Gemini CLI](https://geminicli.com/docs/cli/using-agent-skills/) · [GitHub Copilot](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) | `app-pitfalls 스킬로 이번에 바꾼 로그인 흐름에서 실패할 만한 경우를 찾아줘.` |

터미널 없이 설치하려면 [스킬 ZIP](https://github.com/haechan1103/app-pitfalls/releases/latest/download/app-pitfalls.zip)을 풀고 `app-pitfalls` 폴더 전체를 프로젝트의 `.agents/skills/`에 복사하세요. Claude Code에서는 `.claude/skills/`를 사용하세요. 기존에 개인용 스킬로 설치했다면 그 복사본도 확인하세요. 프로젝트를 신뢰해야 로컬 스킬이 표시되는 도구가 있습니다. 보조 스크립트는 Python 3.9 이상에서 추가 패키지 없이 동작합니다.

### 일반 채팅에서 리뷰를 분석할 때

[스킬 ZIP 받기](https://github.com/haechan1103/app-pitfalls/releases/latest/download/app-pitfalls.zip) · [설치 전 스킬 내용 확인](skills/app-pitfalls)

- **[Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)**에서 코드 실행을 켜고 **Plugins → Add → Upload plugin**에 위 ZIP을 올리세요. **Customize** 메뉴가 보이면 **Skills → + → Create skill → Upload a skill**을 이용하세요.
- **[ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)**에서 워크스페이스가 스킬 업로드를 지원한다면 **Plugins → Skills → Add → Upload from your computer**에서 추가하세요. 대화창에서 `@`로 스킬을 선택할 수 있습니다.

스킬 설치만으로 내 컴퓨터의 앱 코드에 접근할 수는 없습니다. 개인정보를 지운 리뷰 파일이나 공유해도 되는 소스 파일을 첨부하고 “앱 리뷰에서 가장 잦은 불만 두 가지를 묶고, 첨부한 코드에서 확인할 곳을 짚어 줘”라고 요청하세요. 파일 실행이나 외부 연결이 제한된 환경에서는 제공된 자료만으로 점검합니다.

## 내 코드를 열기 전에 시험해 보기

저장소를 내려받은 폴더에서 아래 명령을 실행하세요. 가상 앱에 결제, 푸시 알림, 강제 업데이트 문제가 생길 만한 상황과 정상 동작이 터미널에 차례로 나옵니다. 앱 설치나 실제 결제는 필요 없습니다.

```sh
python3 skills/app-pitfalls/scripts/first_run.py --demo --lang ko
```

[결제 코드](skills/app-pitfalls/evals/checkup-finds-planted-gaps/files/dailybite/src/checkout/pay.ts#L16)는 결제창이 닫힌 다음에 서버로 완료 요청을 보냅니다. 그사이에 앱을 종료하면 주문은 어떻게 될까요? 이 코드는 요청이 빠질 수 있는 지점을 보여 줍니다. 실제 주문이 누락되는지는 서버가 결제를 따로 확인하는지까지 봐야 알 수 있어요.

[연습용 리뷰 30건](skills/app-pitfalls/evals/reviews-to-code/files/reviews.txt)을 넣으면 로그인 실패 표현이 7건이라 로그인 점검이 맨 앞으로 옵니다.

```sh
SK=skills/app-pitfalls
python3 "$SK/scripts/first_run.py" --demo --lang ko --reviews "$SK/evals/reviews-to-code/files/reviews.txt"
```

## 필요할 때 이렇게 요청하세요

| 상황 | 요청 예시 |
|---|---|
| 변경분 점검 | “main 이후에 바꾼 흐름을 보고 회귀 테스트할 곳을 짚어 줘.” |
| 리뷰 분석 | “이 CSV의 불만을 묶어서 가장 흔한 두 가지를 코드에 연결해 줘. 가격 얘기와 기능 요청은 따로 정리해 줘.” |
| 출시 전 | “첫 실행부터 완료 화면까지 따라가서 위험한 순으로 보여 줘. 점수와 판단을 보류한 이유도 알려 줘. 코드는 고치지 마.” |
| 수정 후 | “저장한 지난 점검과 같은 항목을 확인해 줘. 해결된 문제와 다시 발생한 문제를 구분해 줘.” |
| 기획 중 | “점심 픽업 앱을 만들 거야. 결제, 쿠폰, 푸시 알림에서 먼저 결정할 게 뭐야?” |

점수는 **통과·부분 충족·미통과**로 판정한 항목 중 통과한 비율입니다. 판단 불가와 해당 없음은 분모에서 제외하고, 재점검은 두 번 모두 판정한 항목끼리 비교합니다. 기록이 필요하면 “다음에 비교할 수 있게 저장해 줘”라고 요청하세요. 기본 출력은 대화창입니다. 체크박스로 항목을 선택하고 싶을 때만 HTML 내보내기를 요청하세요.

### 명령어로 시험하기

저장소를 내려받은 폴더에서 `APP`을 내 앱 경로로 바꾸세요. 아래 명령은 소스 파일을 읽고 테스트를 추천합니다. 점수는 에이전트가 실제 구현을 확인한 뒤에 매길 수 있습니다.

```sh
SK=skills/app-pitfalls
APP=/path/to/your/app
python3 "$SK/scripts/first_run.py" --project "$APP" --lang ko
python3 "$SK/scripts/first_run.py" --project "$APP" --lang ko --base main
python3 "$SK/scripts/first_run.py" --project "$APP" --lang ko --reviews feedback.csv
python3 "$SK/scripts/review_signals.py" feedback.csv --lang ko
```

저장한 점검은 `python3 "$SK/scripts/report.py" --project "$APP" --lang ko`로 다시 읽을 수 있습니다. 통과 항목과 내부 ID까지 보려면 `--details`를 붙이세요.

현재 작업 중인 변경분은 `--changed`로, 브랜치나 커밋과의 차이는 `--base <ref>`로 지정하세요. [리뷰 파일 형식](skills/app-pitfalls/references/feedback.md) · [점검 방법](skills/app-pitfalls/references/checkup.md)

## 자료 범위

- 6개 언어권에서 인기 순위에 오른 iOS 앱 3,058개의 별점 1~3점 리뷰 **46,387건**에 대해 특정 표현을 집계했습니다. 이 안에서 오작동으로 별도 분류한 **1,688건**을 리뷰 빈도 순위에 사용합니다.
- 공개 저장소 34곳에서 버그로 분류되고 완료로 닫힌 이슈 **10,700건**을 따로 집계했습니다. 이 중 **4,009건**에 병합된 PR이 연결돼 있습니다.
- **53개 유형과 440개 코드 점검 항목, 직접 해 보는 시나리오 26개**를 제공합니다. 표본 빈도는 무엇을 먼저 시험할지 정하는 참고 자료입니다.

로컬 도구는 코드를 외부로 전송하지 않습니다. AI 에이전트에는 사용자가 설정한 데이터 처리 정책이 적용됩니다. 선택 기능인 앱 검색과 리뷰 수집은 Apple에 요청을 보내고, 응답 시간 측정은 허락받은 서버에만 요청합니다. `.app-pitfalls/`에는 코드 경로와 점검 메모가 들어갈 수 있으니 공개 커밋에서 제외하세요.

[MIT 라이선스](LICENSE) · [Lodeary](https://lodeary.com)에서 관리합니다.
