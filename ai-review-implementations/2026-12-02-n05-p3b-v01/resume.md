# 재개 안내 — N05-P3-B 0.1

**현재: 구현·321개 로컬 검사 통과 / 실제 모델 평가 미실시 / 독립 품질 리뷰 통과; 다음 P3-C**

작업 폴더:

```text
<WORKSPACE>/ai-review-implementations/2026-12-02-n05-p3b-v01
```

먼저 README.md → results-and-remaining.md → implementation-notes.md → plan/execution-readiness.md 순서로 읽는다. 원본은 형제 P2 폴더와 ai-review-planning의 P3 평가 계획 폴더다. plan/은 보존 사본이다. 과거 P1-R 문서 검색 작업은 재개하지 않는다.

아래는 위 작업 폴더에서 실행하는 **모델 호출 없는** 로컬 확인이다. 설치된 Node.js를 사용하고 기존 기록을 덮어쓰지 않는다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' 'candidate/scripts/evaluate.mjs' --help
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' 'records/audit-originals.mjs'
```

현재 전체 검사는 321/321 통과했고 코드 해시가 로컬 검사 증명에 묶였다. 코드 변경이나 새 문제가 있을 때만 다음으로 다시 검사한다. 실행 결과는 records/test-runs에 새로 남는다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' 'candidate/scripts/run-tests.mjs' resumed-local-suite
```

다음 권고는 **P3-C의 현재 환경·인증·실제 전송 및 사용자 중단 수신 경로를 사전 확인하는 것**이다. P3-B의 가상 성공이나 과거 F01 로그인으로 대신하지 않는다. 실제 평가까지 요청받으면 새 평가 폴더를 만들고 다음 근거를 연결한다.

- 현재 사용자 요청의 원문과 대상 계획·폴더의 실제 실행 권한 기록.
- 현재 적용본 전체 검사 증명과 원본 보존 결과.
- 현재 경로·인증·고정 모델 설정·도구 차단 관측 원기록. 생산·검사는 후속 P3-C의 일이다.
- 최신 pause/cancel/change를 controlFile/AbortSignal에 전달하는 실제 운영 연결.
- 고정 72 생성 슬롯·12 제어, 입력·출력·실패를 저장할 새 경로.

CLI `--run --live`는 위 권한·환경·검사 파일을 요구한다. 이번에는 그 실행을 하지 않았다. 상세 옵션은 도움말에 있다. 실제 전송 점검용 호출이 필요하면 예정 D01 R1 슬롯에 포함해 기록하고 실패를 재호출로 덮지 않는다. 모델·전송 경로 확인 실패는 나머지 not_run, 개별 내용 오류는 실패 원본으로 남긴다.

재개 시 finished 결과는 재호출하지 않는다. started만 남거나 lock이 남았으면 원격 시작 여부와 기록을 먼저 확인한다. 자동 삭제/강제 재시도로 풀지 않는다. 적용 코드·계획 해시가 바뀌면 이전 슬롯에 이어 쓰지 말고 새 버전을 명시한다.

P3 실제 결과가 나온 뒤 사용자 검토 목록을 주고, 마지막에 P4에서 M1 전체 AC01–AC08을 평가한다. 이번 권고를 진행했다는 이유로 그 후속 완료나 의미 승인을 추정하지 않는다.
