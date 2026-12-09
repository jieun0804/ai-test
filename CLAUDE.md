# The Wagtail Bakery — 현행 판으로 올리기

2022년에 멈춘 bakerydemo를 **Wagtail 8.1 · Django 6 · Python 3.12**로 올린다. 올린 뒤에도 그대로여야 할 기능은 `notes/request.md`의 「유지할 기능」이다.

| 문서 | 자리 |
|---|---|
| 요청(목표 · 유지할 기능) | `notes/request.md` |
| 문제 기록 | `notes/problems.md` |

## 폴더

| 폴더 | Claude 권한 |
|---|---|
| `notes/` | 묻지 않고 쓴다 |
| `tests/expected/` | 고치지 않는다 |
| `requirements/` · `.claude/` | 고칠 때마다 묻는다 |

## 실행 환경

가상환경을 활성화하지 않고 앱 Python을 직접 부른다. 명령은 이 폴더(저장소 루트)에서 실행한다.

- 앱 Python: `.\.venv\Scripts\python.exe`
- 서버: `.\.venv\Scripts\python.exe manage.py runserver 8040`
- 테스트: `.\.venv\Scripts\python.exe manage.py test`

## 보고 형식

1. 결론 한 줄
2. 근거가 있는 표(근거 = 파일:줄 또는 명령 출력)
3. 내가 판단할 것

- 직접 확인하지 못한 것은 「추측」이라고 쓴다.

## 공통 규칙

- 목표 판으로 한 번에 올린다.
- 테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춘다.
- 커밋과 태그는 사람이 한다.
