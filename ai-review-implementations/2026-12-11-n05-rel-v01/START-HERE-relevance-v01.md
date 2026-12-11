# 의미 0.7·other 0.4 적용본 재개 안내

**2026-12-11 Asia/Seoul · M1 미완료 · N05-P3 · 별도 적용·로컬 검사 완료 · 실제 평가 미실행.**

현재 상태는 [결과와 남은 작업](results-and-remaining-relevance-v01.md)과 [선별 근거](relevance-evidence-summary-v01.json)를 따른다. 복사된 이전 START-HERE·README·records는 당시 기록이다.

새 실행 모듈은 candidate/v07, 정책·스키마·자료 연결은 plan-v07이다. 의미 0.7과 other 정책 0.4를 함께 사용한다. 역사적인 controller-v07 이름은 의미 0.7의 실제 연결을 뜻하지 않는다. 현재 새 v07 흐름은 로컬 작성 답변 전용이다.

고정 기대 204개 중 R3-B OC34만 기존 동일성 차원으로 변경했고 OC15 제외 이유를 보강했다. R3-B undetermined/preparation_only/recognized, 실물 동일성 비차단·no_merge_no_delete, 제한 승인을 유지한다. 이전 실제5건·실패1건·미실행13건과 모든 실패 기록을 수정하지 않는다.

다음은 **별도 폴더에서 새 버전을 실제 평가 제어기에 연결하고 로컬 검사하는 일**이다. 현재 환경·전송 사전검사와 고정18건 실제 평가는 그 뒤의 별도 범위다. 이번 로컬 검사 통과를 실행 권한이나 새 환경 통과로 사용하지 않는다. 독립 자료·전체72건·제어12개를 자동 재개하지 않는다.

필수 자료: 새 자산 지문·private 기대/도출·이전 before·고정6쌍·제한 승인 연결과 기존12개 외부 정답표 의존. 누락·불일치는 차단한다. 공개 GitHub는 [선별 소스 범위](PUBLIC-SOURCE-NOTES-relevance-v01.md)이며 독립 실행 묶음이 아니다.

로컬 전체 검사를 다시 수행해야 할 때만 이 적용본 루트에서 다음 명령을 실행한다. 기존 결과를 덮어쓰지 않는 새 기록 폴더를 만들며 외부 모델/프로브를 호출하지 않는다. 변경 없는 반복 검사는 권고하지 않는다.

```powershell
node records/relevance-v01/run-full.mjs verification-new
```

검증 기준은 최종 summary passed, failed/cancelled/skipped/todo0, spec/TAP 합계 일치, 코드 지문 불변이다. 모델 의미 정확성이나 M1 완료 판정은 별도다.
