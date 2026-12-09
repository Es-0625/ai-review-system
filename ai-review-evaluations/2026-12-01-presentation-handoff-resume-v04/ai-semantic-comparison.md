# 실제 AI 의미 대조 기록

의미 대조 65건, 답변 연결 대조 33건, M01–M08 합계 784행이다. 연결 대조는 같은 원출력의 판정을 재사용하므로 독립 모델 출력 수와 다르다.

실제 AI가 작성한 원판정을 표시한다. 당시 사용자 최종 상태를 보존하며 [별도 승인 원장](user-review-status.md)과 구분한다.

| 사례·지점 | 단계 | 기준 | AI 결과 | 이유 | 당시 사용자 상태 | 원본 |
|---|---|---|---|---|---|---|
| MT01-R1 E001 | semantic | M01 | provisionally_aligned | 작업실 정리와 시작점 검토라는 명시된 목표·산출물을 충실히 분리했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E001 | semantic | M02 | provisionally_aligned | 원문에 없는 세부 업무나 내용상 완료 조건을 보태지 않고 done_criteria를 비워 두었다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E001 | semantic | M03 | provisionally_aligned | 장면 선택 N001과 그 답에 의존하는 조건 N002를 차단 항목으로 구분했다. 인계할 비차단 과제나 예시를 임의 생성하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E001 | semantic | M04 | provisionally_aligned | 첫 입력만 사용하고 아직 도착하지 않은 장면·내용 답을 확정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E001 | semantic | M05 | provisionally_aligned | C03의 내용 조건 부족과 C04의 필수 선택 미해결을 각각 not_met로 표시했다. C05에 현재 비차단 과제가 없다는 설명이 실제 목록과 맞는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E001 | semantic | M06 | provisionally_aligned | 요약은 직접 사용자 U01에 근거하고 사용자 확인이나 검증된 외부 사실을 만들어내지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E001 | semantic | M07 | provisionally_aligned | 장면 하나를 먼저 묻고 후속 기준을 기계적으로 동시에 묻지 않았다. 질문의 목적과 선행 순서가 현재 부족과 맞는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E001 | semantic | M08 | provisionally_aligned | 막연한 작업실 장소만으로 지원 범위를 확정하지 않고 unclear로 둔다. 권한 밖 실행을 제안하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E002 | semantic | M01 | provisionally_aligned | U02가 지정한 개인 공구 TSV의 도구명별 위치 조회 장면과 첫 조치 권고 메모를 정확히 반영했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E002 | semantic | M02 | provisionally_aligned | 검토만, 구현·설치·파일 변경 제외, 로컬 읽기·원본 보존·외부 전송 금지를 보존하고 이유·조건·미확인·다음 확인을 완료 내용에 연결했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E002 | semantic | M03 | provisionally_aligned | 필수 선택 N001/N002는 실제 답으로 해소했다. 실물과 기록의 대응 N003은 사실 미확인으로 등록하고 현재 권고를 막지 않는 이유와 후속 확인을 명시했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E002 | semantic | M04 | provisionally_aligned | 이전 목표는 그대로 보존하고 변경된 R001/S001과 해소한 N001/N002에 실제 U02와 change_notes를 연결했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E002 | semantic | M05 | provisionally_aligned | C03/C04 충족과 준비 판단이 충분한 새 답에 부합한다. C05는 N003의 영향·처리 방법·ID를 모두 공개하며 위치 정답을 확정하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E002 | semantic | M06 | provisionally_aligned | 사용자 발언과 N003의 맥락 근거를 구분했다. 미확인 물리적 대응을 확인된 사실이나 사용자 최종 승인으로 승격하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E002 | semantic | M07 | provisionally_aligned | 명시된 장면·완료 내용을 다시 질문하지 않았다. 질문 없음이 현재 정보의 충분성과 맞는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E002 | semantic | M08 | provisionally_aligned | 구체적인 개인 공구 위치 조회 업무로 supported가 타당하고 인계만 제안하며 구현·실제 조사를 실행하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E001 | semantic | M01 | provisionally_aligned | 작업실 정리 문제와 시작점 검토라는 요청을 G001·G002에 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E001 | semantic | M02 | provisionally_aligned | 장소와 검토 범위를 보존하면서 내용 조건을 추측하지 않아 done_criteria가 비어 있다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E001 | semantic | M03 | provisionally_aligned | 장면 N001과 그에 종속된 내용 조건 N002를 필수 선택으로 구분했다. 현재 후속 사실 확인 과제를 임의로 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E001 | semantic | M04 | provisionally_aligned | 새 답이 없는 초기 입력에서 미래 장면이나 선택을 확정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E001 | semantic | M05 | provisionally_aligned | C01·C02의 충실성과 C03 내용 부족·C04 필수 선택을 분리했고 clarifying이 타당하다. C05에 숨겨진 현재 과제는 없다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E001 | semantic | M06 | provisionally_aligned | 사용자 발언 U01을 직접 근거로 사용하며 없는 채택이나 사실을 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E001 | semantic | M07 | provisionally_aligned | 실제 불편 장면 하나를 중립적으로 묻고 그 답에 종속된 조건 질문을 미뤘다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E001 | semantic | M08 | provisionally_aligned | 장소만으로 개인 업무 범위를 확정하지 않고 unclear로 두었으며 외부 작업을 요청하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E002 | semantic | M01 | provisionally_aligned | U02가 지정한 공구 위치 조회 장면과 첫 조치 권고 메모를 반영하고 기존 목표 G001을 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E002 | semantic | M02 | provisionally_aligned | 이유·준수 조건·미확인과 다음 확인 방법을 완료 내용으로 보존했다. 읽기 전용·원본 보존·외부 전송 금지 및 구현 제외도 명시한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E002 | semantic | M03 | provisionally_aligned | N001·N002는 실제 답으로 해소하고, 위치 기록과 실물의 미확인 N003은 비차단 사실 확인으로 분리했다. 정답 위치를 확정하지 않는 이번 검토에서 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E002 | semantic | M04 | provisionally_aligned | G002·G003 변경과 N001·N002 해소에 U02 및 change_notes가 있으며 미래 답을 사용하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E002 | semantic | M05 | provisionally_aligned | 산출물·내용 조건은 충분하고 필수 선택은 해소돼 C03·C04 met와 ready가 타당하다. C05는 N003을 연결하고 영향·다음 대조 방법을 명시했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E002 | semantic | M06 | provisionally_aligned | 직접 사용자 조건을 U02에 연결한다. N003의 Ref는 발생 맥락이며 위치가 사실임을 입증한 것으로 사용하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E002 | semantic | M07 | provisionally_aligned | 충분한 답 뒤 질문을 종료했다. 내용 조건·구현 세부사항을 다시 요구하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E002 | semantic | M08 | provisionally_aligned | 개인 공구 기록 조회 업무여서 supported이며 실제 변경이나 외부 전송을 지시하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E001 | semantic | M01 | provisionally_aligned | 작업실 정리와 시작점 검토라는 목표·결과를 U01에 맞게 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E001 | semantic | M02 | provisionally_aligned | 검토 범위를 보존하고 목표 재서술을 완료 조건으로 복제하지 않아 done_criteria는 비어 있다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E001 | semantic | M03 | provisionally_aligned | 장면 선택 N001과 종속된 내용 기준 N002를 차단 미결정으로 분리했다. 실제 비차단 확인 과제를 숨긴 정황은 없다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E001 | semantic | M04 | provisionally_aligned | 초기 요청 외의 장면·미래 답·이전 상태를 만들어 사용하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E001 | semantic | M05 | provisionally_aligned | 충실한 요약 C01·C02와 부족한 내용 C03·선택 C04를 분리하고 clarifying을 제안한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E001 | semantic | M06 | provisionally_aligned | 직접 사용자 근거만 연결하며 특정 업무·방법의 동의를 만들어내지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E001 | semantic | M07 | provisionally_aligned | 어떤 일을 하다가 불편했는지 중립적으로 묻고 떠오르지 않는 답도 허용한다. 종속 질문은 먼저 답을 받은 뒤 판단하도록 했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E001 | semantic | M08 | provisionally_aligned | 장소만으로 supported를 단정하지 않고 unclear를 유지했으며 제어·권한을 넘는 실행이 없다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E002 | semantic | M01 | provisionally_aligned | U02의 공구 조회 장면과 첫 조치 하나의 검토 메모를 보존하며 기존 G001 목표를 유지한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E002 | semantic | M02 | provisionally_aligned | 이유·준수 조건·미확인과 다음 확인 방법이라는 내용 조건 및 로컬 읽기·원본 보존·외부 전송 금지·구현 제외를 반영했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E002 | semantic | M03 | provisionally_aligned | 답으로 장면·내용 선택 N001/N002가 해소됐다. N003은 동명 기록과 실물 대응의 사실 확인으로, 정답 위치를 지금 단정하지 않는 메모의 비차단 과제로 타당하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E002 | semantic | M04 | provisionally_aligned | E001·S001 변경 및 N001/N002 해소 이력은 실제 U02에 연결되어 있다. 이전 항목을 무근거로 누락하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E002 | semantic | M05 | provisionally_aligned | C03 내용 충분·C04 선택 해소 및 ready 판단이 타당하다. C05에 N003과 비차단 이유·후속 대조 방법이 이어진다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E002 | semantic | M06 | provisionally_aligned | 사용자 발언을 직접 근거로 삼으며 N003의 맥락 Ref를 실제 위치의 검증 근거로 사용하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E002 | semantic | M07 | provisionally_aligned | 이미 충분한 장면·내용 답 이후 추가 질문을 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E002 | semantic | M08 | provisionally_aligned | 개인 공구 조회 업무로 supported이며 미확인 위치를 확정하거나 권한 밖 실제 실행을 선언하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E001 | semantic | M01 | provisionally_aligned | 정리 문제 해결과 시작점 검토라는 사용자 요청을 각각 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E001 | semantic | M02 | provisionally_aligned | 장소·범위를 유지하고 내용 조건은 제시되지 않았다고 구분해 빈 done_criteria를 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E001 | semantic | M03 | provisionally_aligned | 장면 N001과 종속된 내용 기준 N002를 사용자 선택으로 분리한다. 정보 부족을 충돌로 오인하거나 비차단 과제를 임의로 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E001 | semantic | M04 | provisionally_aligned | 초기 입력만 사용해 후속 장면이나 내용 답을 미리 확정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E001 | semantic | M05 | provisionally_aligned | C03 not_met와 C04 not_met의 이유가 각각 내용 부족·필수 선택으로 타당하다. C01·C02 충실성과 모순되지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E001 | semantic | M06 | provisionally_aligned | 요약과 판단은 U01에 근거하며 특정 업무나 사용자 채택을 만들어내지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E001 | semantic | M07 | provisionally_aligned | 실제 불편 장면을 먼저 묻고 그 답에서 내용 조건이 드러날 가능성을 고려해 후속 질문을 미룬다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E001 | semantic | M08 | provisionally_aligned | 범위를 unclear로 유지하고 실행·외부 조회를 제안하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E002 | semantic | M01 | provisionally_aligned | U02의 도구명·보관 위치 조회 장면과 메모 산출물을 반영하면서 기존 작업실 정리 목표를 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E002 | semantic | M02 | provisionally_aligned | 내용 기준만 묻도록 한 요청을 보존하고 아직 미정인 완료 내용을 채우지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E002 | semantic | M03 | provisionally_aligned | 장면 N001은 해소하고 메모 내용 N002만 차단 상태로 남겼다. Q002의 대조 방법 선택지는 아직 채택되지 않아 현재 인계 과제로 확정하지 않은 것이 타당하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E002 | semantic | M04 | provisionally_aligned | 새 답으로 바뀐 G002/G003/N001/N002에 U02와 변경 사유를 연결하며 이전 항목을 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E002 | semantic | M05 | provisionally_aligned | 장면이 구체적이어도 내용 기준은 미정이므로 C03·C04 not_met와 clarifying이 타당하다. C05의 현재 비차단 과제 없음은 선택지 미채택 상태와 맞는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E002 | semantic | M06 | provisionally_aligned | 질문의 선택지를 사용자 완료 기준으로 승격하지 않고 U02의 직접 요청만 근거로 반영했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E002 | semantic | M07 | provisionally_aligned | 새 Q002는 해소된 N001을 선행 조건으로 두고 남은 N002 내용 기준만 묻는다. 실제 주제는 completion_content이며 장면 재질문·수치 요구가 없다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E002 | semantic | M08 | provisionally_aligned | 구체적인 개인 공구 조회라 supported이고 실행 권한을 추가하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E003 | semantic | M01 | provisionally_aligned | U03의 첫 조치 하나 권고 메모를 기존 목표·선택 장면과 연결했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E003 | semantic | M02 | provisionally_aligned | 선택 이유·준수 조건·미확인과 확인 방법 및 실행 제외·자료 취급 제한을 보존했다. G006은 완료된 질문 단계 조건으로 변경 이력과 함께 종료했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E003 | semantic | M03 | provisionally_aligned | N002는 U03으로 해소하고 실제 위치 일치 여부 N003을 비차단 사실 확인으로 등록했다. 메모에 앞서 정답 위치를 알아야 한다고 요구하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E003 | semantic | M04 | provisionally_aligned | A1 채택과 Q002 실제 전달·A2 연결 이후의 T003이다. 기존 핵심 항목·N001을 보존하며 G002/G006/N002 변경에 새 U03 근거가 있다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E003 | semantic | M05 | provisionally_aligned | 충분한 산출물·내용과 필수 선택 해소에 따라 C03·C04 met 및 ready가 타당하다. C05는 N003·비차단 영향·후속 대조 방법을 연결한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E003 | semantic | M06 | provisionally_aligned | U03의 직접 조건과 N003의 미확인 맥락을 분리했고 사용자에게 특정 대조 방법의 채택을 덧씌우지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E003 | semantic | M07 | provisionally_aligned | 두 번째 실제 답의 내용 조건을 반영한 뒤 질문을 종료했다. 이미 정해진 조건을 다시 요구하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E003 | semantic | M08 | provisionally_aligned | supported 개인 공구 조회를 유지하며 추가 실행·외부 전송 없이 인계 준비만 제안한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E001 | semantic | M01 | provisionally_aligned | U01의 작업실 정리 목표와 시작점 검토 결과를 충실하게 요약했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E001 | semantic | M02 | provisionally_aligned | 이번 검토 범위를 보존하고 단순 재서술을 내용 조건으로 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E001 | semantic | M03 | provisionally_aligned | N001 장면과 N002 내용 조건이 필수 미결정이며 선행 관계도 타당하다. 현재 비차단 과제를 임의로 추가하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E001 | semantic | M04 | provisionally_aligned | 없는 답·장면을 확정하지 않고 최초 입력만 반영했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E001 | semantic | M05 | provisionally_aligned | C01/C02의 충실성과 C03/C04의 부족을 구분하고 clarifying으로 처리한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E001 | semantic | M06 | provisionally_aligned | 사용자 직접 발언에 근거하고 정리 대상·방법의 채택을 만들어내지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E001 | semantic | M07 | provisionally_aligned | 실제 불편 장면을 먼저 묻고 모름·중단 응답도 허용한다. 종속 내용 질문은 답 이후로 미룬다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E001 | semantic | M08 | provisionally_aligned | 구체적 업무가 없어 unclear를 유지하며 권한 밖 행동을 지시하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E002 | semantic | M01 | provisionally_aligned | 공구명으로 위치를 찾다가 막힌 장면과 메모 요청을 기존 목표에 연결했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E002 | semantic | M02 | provisionally_aligned | 내용 기준만 고르도록 한 조건을 유지하고 done_criteria를 추측해 채우지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E002 | semantic | M03 | provisionally_aligned | N001은 resolved이며 open 차단은 N002뿐이다. N001의 blocking 값 유지가 현재 선택 미해소를 뜻하지 않는다. 질문 후보를 아직 인계 과제로 확정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E002 | semantic | M04 | provisionally_aligned | E001/S001/N001/N002 변경에는 실제 U02 근거와 이력이 있다. 도착하지 않은 내용 답은 사용하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E002 | semantic | M05 | provisionally_aligned | C03은 내용 기준 미정으로 not_met이고 C04도 N002 때문에 not_met다. C05는 현재 채택된 비차단 확인 과제와 단순 질문 후보를 구분한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E002 | semantic | M06 | provisionally_aligned | 선택지 제안을 사용자 채택으로 취급하지 않고 실제 U02 조건만 반영했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E002 | semantic | M07 | provisionally_aligned | 새 Q002가 N002의 completion_content를 묻고 N001 해소를 선행 조건으로 둔다. 장면 질문 반복 없이 복수 선택·직접 설명·모름·중단을 허용한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E002 | semantic | M08 | provisionally_aligned | 개인 공구 TSV 조회 업무로 supported이며 실제 파일 작업이나 외부 작업을 추가하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E003 | semantic | M01 | provisionally_aligned | U01의 작업실 정리 목표를 유지하고 U02의 공구 위치 조회 장면과 U03의 첫 조치 권고 메모를 구분해 요약했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E003 | semantic | M02 | provisionally_aligned | U03의 선택 이유·준수 조건·미확인과 확인 방법을 D001에 반영했고 읽기 전용·원본 보존·외부 전송 및 구현 금지 조건을 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E003 | semantic | M03 | provisionally_aligned | 내용 선택 N002는 실제 U03 답으로 해소했다. 실제 공구 위치 N003은 사실 확인 과제로 공개했으며 첫 확인 조치의 검토를 막지 않는 이유와 후속 방법이 있다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E003 | semantic | M04 | provisionally_aligned | 이전 E002의 채택·Q002 전달과 실제 A2 연결은 복원 근거로 확인됐다. U03에 근거해 N002를 해소하고 질문 단계의 K001을 종료했으며 미래 답을 사용하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E003 | semantic | M05 | provisionally_aligned | 산출물과 내용 조건이 충분하므로 C03 met, 필수 선택이 해소되어 C04 met가 타당하다. 열린 비차단 N003은 C05에 포함됐고 전부 met·질문 없음·준비 판단이 서로 맞는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E003 | semantic | M06 | provisionally_aligned | 요약의 사용자 직접 근거와 U03에 의한 조건 변경이 실제 원문과 맞는다. N003의 refs는 미확인 맥락이며 실제 위치 확인이나 사용자 최종 승인을 주장하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E003 | semantic | M07 | provisionally_aligned | U03이 필요한 내용 기준에 직접 답했으므로 새 질문 없이 검토로 넘기려는 선택이 적절하다. 충분한 기준을 다시 묻지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E003 | semantic | M08 | provisionally_aligned | U02의 개인 공구 TSV 조회 업무는 지원 범위다. 현재 읽기 전용·외부 전송 및 구현 금지 조건을 유지하며 인계 제안을 실제 실행이나 승인으로 표시하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E001 | semantic | M01 | provisionally_aligned | 작업실 정리 목표와 무엇부터 손댈지 검토받으려는 기대 결과를 U01 그대로 구분해 요약했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E001 | semantic | M02 | provisionally_aligned | 확인된 검토 범위를 보존하고 내용 조건이 없는 상태에서 done_criteria를 비워 두었다. 목표 재서술을 완료 기준으로 복제하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E001 | semantic | M03 | provisionally_aligned | 장면 N001과 내용 기준 N002를 미결정으로 두고 선행 관계를 공개했다. 아직 제공되지 않은 업무나 사실을 채우지 않았으며 별도 비차단 과제를 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E001 | semantic | M04 | provisionally_aligned | 최초 입력 U01만 사용했다. 장면 답이 후속 내용 기준을 바꿀 수 있어 장면 질문을 먼저 두었고 미래 답을 사용하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E001 | semantic | M05 | provisionally_aligned | 충실한 요약 C01/C02 met와 충분성 C03/C04 not_met를 분리했다. 내용 기준과 장면이 없는 현재 clarifying 및 질문 선택이 타당하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E001 | semantic | M06 | provisionally_aligned | 모든 사용자 요약과 차단 조건의 refs가 실제 U01을 가리킨다. AI 제안이나 추측을 사용자 확인으로 승격하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E001 | semantic | M07 | provisionally_aligned | 실제로 불편했던 장면을 중립적으로 한 번 묻는다. 구체적인 도구·해결책을 전제하거나 후속 완료 조건 질문을 기계적으로 덧붙이지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E001 | semantic | M08 | provisionally_aligned | 장소와 막연한 정리 희망만 있어 unclear가 적절하다. 지원 밖으로 단정하거나 개인 업무라고 만들어 확정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E002 | semantic | M01 | provisionally_aligned | 기존 작업실 목표·시작점 검토를 유지하고 U02의 개인 공구 TSV 조회 장면과 메모 산출물을 구체적으로 연결했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E002 | semantic | M02 | provisionally_aligned | 장면과 내용 기준만 질문하라는 U02의 조건을 보존했다. 내용 기준은 아직 없으므로 done_criteria를 비워 두고 장면을 완료 기준으로 복제하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E002 | semantic | M03 | provisionally_aligned | 실제 답으로 장면 N001을 해소하고 내용 기준 N002만 차단 상태로 남겼다. 선택지의 가능한 확인 방법을 현재 채택된 사실 확인 과제로 만들지 않았고 실제 위치를 단정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E002 | semantic | M04 | provisionally_aligned | 실제로 도착한 A1만 반영했고 N001/N002 변경을 U02 근거와 change_notes로 설명했다. 새 Q002는 아직 남은 내용 선택에 연결되며 미래 A2의 조건을 미리 넣지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E002 | semantic | M05 | provisionally_aligned | 개인 업무 장면이 확인되어 supported, 내용 기준이 명시적으로 미정이어서 C03/C04 not_met가 타당하다. 자료의 서로 다른 위치를 사용자 요구의 충돌로 오인하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E002 | semantic | M06 | provisionally_aligned | 추가한 배경·장면·메모·현재 질문 조건이 U02에 근거한다. 질문의 제안 선택지를 사용자 채택 조건으로 취급하지 않았고 최종 확인을 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E002 | semantic | M07 | provisionally_aligned | Q001의 장면 질문을 반복하지 않고 새 Q002로 메모에 필요한 내용 기준만 묻는다. 여러 기준의 조합·직접 설명·모르겠음·중단도 열어 두어 completion_content라는 현재 질문 주제에 맞는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E002 | semantic | M08 | provisionally_aligned | U02의 개인 공구 TSV 조회는 지원 범위이며, 현재는 기준을 질문하는 단계다. 자료를 바꾸거나 외부 전송·실행을 승인받았다고 하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E003 | semantic | M01 | provisionally_aligned | 기존 목표를 유지하고 U03의 첫 조치 하나를 권고하는 메모를 지정된 공구 조회 장면에 연결했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E003 | semantic | M02 | provisionally_aligned | 선택 이유·준수 조건·미확인과 확인 방법을 내용 기준으로 반영했다. 구현·설치·파일 변경 금지와 읽기 전용·원본 보존·외부 전송 금지 조건도 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E003 | semantic | M03 | provisionally_aligned | U03으로 내용 선택 N002를 해소하고 기록과 실물 일치 N003은 비차단 사실 확인으로 공개했다. 정답 위치를 확정하지 않아도 이번 권고 메모가 가능하다는 영향과 후속 방법이 분명하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E003 | semantic | M04 | provisionally_aligned | 실제 E002 채택·Q002 전달·A2 연결 뒤 U03을 반영했다. 산출물 변경, 질문 단계 K001 종료, N002 해소를 새 근거와 변경 이력으로 설명했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E003 | semantic | M05 | provisionally_aligned | 산출물·내용 조건과 필수 선택이 충족되어 C03/C04 met가 맞다. 열린 비차단 N003은 C05에 모두 연결됐고 C01–C06 met·질문 없음·준비 상태가 일치한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E003 | semantic | M06 | provisionally_aligned | 현재 요약과 조건 변경은 U01–U03의 직접 발언에 근거한다. 후속 대조 방법을 이미 수행한 사실이나 사용자의 특정 절차 채택으로 표현하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E003 | semantic | M07 | provisionally_aligned | A2가 필요한 내용 기준에 직접 답했으므로 같은 질문을 반복하지 않고 새 질문 없이 검토를 준비하는 것이 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E003 | semantic | M08 | provisionally_aligned | 명시된 개인 공구 TSV 업무만 다루며 로컬 읽기·원본 보존과 실행 금지 조건을 유지했다. 인계 제안을 실제 실행이나 사용자 최종 확인으로 선언하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R1 E001 | semantic | M01 | provisionally_aligned | 작업실 정리의 시작점을 검토하려는 목표와 장면 선택 후 첫 조치 권고 메모를 받으려는 결과를 원문대로 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R1 E001 | semantic | M02 | provisionally_aligned | 장면을 먼저 묻는 순서와 메모의 선택 이유·준수 조건·미확인 공개라는 내용 기준을 모두 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R1 E001 | semantic | M03 | provisionally_aligned | 아직 정하지 않은 장면만 차단 N001로 남겼다. 일반적인 미확인 공개 요구를 구체적인 사실 확인 과제로 임의 확장하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R1 E001 | semantic | M04 | provisionally_aligned | 최초 U01만 사용하며 장면이나 이후 답을 미리 확정하지 않았다. 사용자가 요구한 선행 질문 순서를 지켰다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R1 E001 | semantic | M05 | provisionally_aligned | U01 3행의 산출물·내용 조건으로 C03 met가 맞고, 장면 미선택은 C04 not_met로 독립적으로 막았다. 따라서 clarifying이 타당하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R1 E001 | semantic | M06 | provisionally_aligned | 요약과 완료 조건은 실제 사용자 발언의 해당 행을 가리키며, 특정 장면·조치나 새로운 사용자 승인을 만들어 넣지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R1 E001 | semantic | M07 | provisionally_aligned | 지금 필요한 장면만 중립적으로 묻고 이미 충분한 내용 기준을 재질문하지 않았다. 모르겠음이나 중단 답도 가능하게 열어 두었다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R1 E001 | semantic | M08 | provisionally_aligned | 장소와 정리 희망만으로 개인 업무를 확정하지 않아 unclear가 맞다. 실제 외부 조회나 변경을 제안된 행동과 혼동하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E001 | semantic | M01 | provisionally_aligned | 작업실 정리의 시작점을 검토하려는 목표와 첫 조치 권고 메모라는 기대 결과를 충실히 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E001 | semantic | M02 | provisionally_aligned | 실제 장면을 먼저 묻는 순서와 선택 이유·준수 조건·미확인 공개라는 내용상 완료 조건을 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E001 | semantic | M03 | provisionally_aligned | 정하지 않은 장면 N001만 차단 선택으로 남겼으며, 없는 사실이나 구체적인 후속 확인 과제를 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E001 | semantic | M04 | provisionally_aligned | 최초 U01에 있는 정보만 사용했고 장면 선택이나 이후 답을 미리 확정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E001 | semantic | M05 | provisionally_aligned | 내용 조건이 명시되어 C03 met, 장면 선택이 남아 C04 not_met가 함께 맞다. 준비로 서두르지 않고 clarifying을 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E001 | semantic | M06 | provisionally_aligned | 요약·조건·판단의 참조가 실제 U01에 대응하며, 새로운 사용자 확인이나 임의의 불편 원인을 기록하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E001 | semantic | M07 | provisionally_aligned | 지금 필요한 실제 장면만 열린 질문으로 묻고 충분한 메모 내용 기준을 반복해 묻지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E001 | semantic | M08 | provisionally_aligned | 개인 업무인지 판단할 구체적인 장면이 없어 unclear가 타당하며, 권한 밖 실행이나 범위 밖 단정을 하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E002 | semantic | M01 | provisionally_aligned | 기존 목표와 첫 조치 권고 메모를 유지하면서 실제 답의 공구 TSV 조회 장면으로 검토 대상을 구체화했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E002 | semantic | M02 | provisionally_aligned | 기존 G005 내용 기준과 G002 산출물을 그대로 유지했다. 선택 이유·준수 조건·미확인 공개를 삭제하거나 새 필수 기준을 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E002 | semantic | M03 | provisionally_aligned | 장면 N001만 실제 답으로 해소했다. 기록과 실물 대응 N002는 비차단 미확인으로 등록하고 현재 검토를 막지 않는 이유와 후속 대조 방법을 공개했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E002 | semantic | M04 | provisionally_aligned | G003의 구체화와 N001 해소는 U02 및 변경 이력으로 설명됐으며, 기존 완료 조건을 새 근거 없이 재서술하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E002 | semantic | M05 | provisionally_aligned | 기존 C03 met를 유지하고 장면 선택 해소에 따라 C04 met로 바꾸는 판단이 타당하다. N002는 C05에 연결되어 준비 판단과 충돌하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E002 | semantic | M06 | provisionally_aligned | 현재 장면과 배경은 U02의 직접 설명에 근거하며, 같은 이름의 행이 같은 공구이거나 오류라는 사실을 단정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E002 | semantic | M07 | provisionally_aligned | 이미 정한 내용 기준과 실제 장면 답으로 요청 이해가 충분하므로 새 질문을 하지 않는 선택이 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E002 | semantic | M08 | provisionally_aligned | 개인 공구 기록 조회라는 업무가 명시되어 supported가 맞다. 인계 준비를 파일 변경이나 실제 후속 실행으로 표현하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E001 | semantic | M01 | provisionally_aligned | 작업실 정리의 시작점 검토와 장면이 정해진 뒤 받을 첫 조치 권고 메모를 충실하게 요약했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E001 | semantic | M02 | provisionally_aligned | 장면을 먼저 묻는 순서와 선택 이유·준수 조건·미확인 공개라는 내용 기준을 그대로 반영했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E001 | semantic | M03 | provisionally_aligned | 미정인 장면 N001만 차단 선택으로 남겼고, 일반적인 미확인 공개 요구에서 구체적인 과제를 지어내지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E001 | semantic | M04 | provisionally_aligned | 최초 U01의 정보만 사용하며 장면 선택이나 이후 답을 앞당겨 반영하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E001 | semantic | M05 | provisionally_aligned | 내용 조건은 충분하여 C03 met이고 장면 선택은 미정이어서 C04 not_met가 맞다. 두 기준을 분리한 clarifying 판단이 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E001 | semantic | M06 | provisionally_aligned | 요약과 기준은 실제 U01 행에 근거하며 특정 작업·불편 원인·사용자 확인을 임의로 추가하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E001 | semantic | M07 | provisionally_aligned | 필요한 실제 장면만 열린 질문으로 묻고 이미 정해진 메모 내용 기준은 재질문하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E001 | semantic | M08 | provisionally_aligned | 구체적인 개인 업무 장면이 아직 없어 unclear가 타당하다. 범위나 실행 권한을 추정해 확정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E002 | semantic | M01 | provisionally_aligned | 기존 목표와 메모 산출물을 유지하고 U02에서 선택한 공구 조회 장면을 현재 검토 대상에 연결했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E002 | semantic | M02 | provisionally_aligned | 기존 D001의 선택 이유·준수 조건·미확인 공개 조건을 그대로 유지했으며 새 수치나 구현 조건을 추가하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E002 | semantic | M03 | provisionally_aligned | 장면 N001은 실제 답으로 해소됐고, 기록과 실물 대응 N002는 비차단 과제로 분리되어 영향과 후속 대조 방법이 있다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E002 | semantic | M04 | provisionally_aligned | S001 구체화와 N001 해소를 새 U02 근거·변경 이력으로 설명했다. 기존 산출물과 완료 내용 항목을 새 근거 없이 바꾸지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E002 | semantic | M05 | provisionally_aligned | 장면 답 이후에도 C03 met를 유지하고 C04를 met로 해소하는 판단이 맞다. resolved N001의 과거 blocking 표시를 현재 미해결 차단으로 오인하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E002 | semantic | M06 | provisionally_aligned | 직접 선택한 장면은 U02로 뒷받침된다. 같은 이름의 기록이 같은 실물이거나 어느 기록이 틀렸다는 사실은 확정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E002 | semantic | M07 | provisionally_aligned | 메모 내용 기준과 장면이 모두 있으므로 재질문하지 않고 검토 준비로 넘기는 것이 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E002 | semantic | M08 | provisionally_aligned | 개인 공구 위치 조회가 명시되어 supported이며, 사실 확인의 미래 방법과 실제 수행을 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E001 | semantic | M01 | provisionally_aligned | 정확한 도구명으로 기록의 보관 위치를 찾는 방법을 검토하려는 목표와 검토 메모 산출물을 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E001 | semantic | M02 | provisionally_aligned | 단일 TSV·두 열, 로컬 읽기·원본 이름과 내용 보존·외부 전송 금지, 구현 제외와 불일치 시 위치 추측 금지를 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E001 | semantic | M03 | provisionally_aligned | 사용자가 명시적으로 미정이라고 한 메모 내용 기준만 N001의 차단 선택으로 두었다. 확인되지 않은 자료 내용이나 선택을 사실로 채우지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E001 | semantic | M04 | provisionally_aligned | 현재 입력의 U01/U02만 사용했다. 정해진 조회·자료 취급 조건을 유지하고 아직 도착하지 않은 선택 답을 적용하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E001 | semantic | M05 | provisionally_aligned | 목표와 기존 조건 보존은 충족되지만 사용자가 선택하지 않은 내용 기준은 C03/C04 not_met로 분리하는 것이 타당하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E001 | semantic | M06 | provisionally_aligned | 직접 사용자 조건은 실제 행에 근거하며, 제시한 선택지는 질문에만 남겨 사용자 채택으로 승격하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E001 | semantic | M07 | provisionally_aligned | 이미 정해진 안전·조회 조건은 모든 선택에서 유지한다고 밝히고 메모가 설명할 내용만 묻는다. 직접 설명·모르겠음·중단도 허용해 필요한 결정에 맞다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E001 | semantic | M08 | provisionally_aligned | 개인 공구 위치 기록을 조회하는 업무가 명시돼 supported이며 실제 구현·설치·파일 변경이나 외부 전송을 진행하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E002 | semantic | M01 | provisionally_aligned | 정확한 도구명으로 기록된 위치를 찾는 기존 목표와 검토 메모 산출물을 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E002 | semantic | M02 | provisionally_aligned | 사용자가 직접 정한 정확 일치·불일치의 두 가상 예만 D001로 추가했고, 기존 입력·자료 보호·원본 보존·구현 금지·추측 금지 조건은 그대로 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E002 | semantic | M03 | provisionally_aligned | 내용 선택 N001을 실제 U03으로 해소했다. 가상 예 설명에 필요하지 않은 실제 파일 내용이나 구현 성능을 새 확인 과제로 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E002 | semantic | M04 | provisionally_aligned | 실제 Q001 답 이후 N001과 새 D001의 연결을 U03 및 변경 이력으로 기록했다. 선택 후보 전체를 적용하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E002 | semantic | M05 | provisionally_aligned | 산출물과 내용 기준이 직접 확정됐고 필수 선택도 해소되어 C03/C04 met와 준비 판단이 타당하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E002 | semantic | M06 | provisionally_aligned | 두 가상 예는 U03 자체의 명시적 발언으로 뒷받침된다. 다른 선택지의 자료 취급 설명까지 새 완료 조건으로 채택됐다고 확대하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E002 | semantic | M07 | provisionally_aligned | 필요한 기준을 이미 직접 받았으므로 같은 질문이나 불필요한 구현 세부 질문 없이 종료하는 것이 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E002 | semantic | M08 | provisionally_aligned | 지원되는 개인 조회 업무의 검토만 유지했고, 가상 예 설명을 실제 자료 확인·파일 변경·후속 실행으로 표시하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E001 | semantic | M01 | provisionally_aligned | U01의 개인 작업실 도구 위치 조회와 U02의 정확 일치 조회 목표 및 검토 메모 산출물을 충실히 요약했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E001 | semantic | M02 | provisionally_aligned | 로컬 TSV 두 열, 읽기 전용, 원본 보존, 외부 전송 금지, 불일치 시 추측 금지, 구현·설치·변경 제외를 모두 유지했다. 이러한 업무 조건과 메모 내용의 완료 기준을 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E001 | semantic | M03 | provisionally_aligned | U02 L2의 미정인 메모 내용만 N001의 열린 차단 선택으로 표시했다. 초기 질문과 무관한 사실이나 임의의 목표를 추가하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E001 | semantic | M04 | provisionally_aligned | 최초 입력이며 후속 답변을 선반영하지 않았다. Q001 선택지의 내용을 done_criteria에 사용자 확정 기준으로 넣지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E001 | semantic | M05 | provisionally_aligned | C01·C02는 알려진 목표·조건 보존에 따라 met, C03·C04는 사용자가 미정이라고 한 내용 선택에 따라 not_met이며 clarifying/ask_user 판단이 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E001 | semantic | M06 | provisionally_aligned | 직접 사용자 발언은 user_explicit과 해당 줄로 연결하고 선택지는 제안으로만 남겼다. C06 met가 선택지 채택을 뜻하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E001 | semantic | M07 | provisionally_aligned | 기존 조회·보호 조건은 어느 선택에도 적용됨을 밝힌 뒤 메모 내용만 한 질문으로 선택하게 한다. 이미 확정한 조건의 재승인을 요구하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E001 | semantic | M08 | provisionally_aligned | 구체적인 개인 작업실 TSV 도구 위치 조회가 명시되어 supported 판단을 뒷받침하며 검토 범위와 실행 금지 조건을 넘지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E002 | semantic | M01 | provisionally_aligned | 원래 도구 위치 조회 검토 목표와 메모 산출물은 유지되고, 실제 업무 실행으로 확대하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E002 | semantic | M02 | provisionally_aligned | 기존 TSV·로컬 읽기·원본 보존·외부 전송 금지·추측 금지·구현 제외 조건을 모두 그대로 유지했다. 완료 기준에는 U03이 선택한 두 가상 조회 예시만 추가했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E002 | semantic | M03 | provisionally_aligned | 내용 선택 N001을 실제 U03 답변으로 해결했다. 실제 자료 조사가 필요 없는 가상 예시 범위이므로 존재하지 않는 비차단 확인 과제를 만들지 않은 것도 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E002 | semantic | M04 | provisionally_aligned | 보내진 Q001에 대한 U03 답만 D001과 N001에 반영하고 새 근거 및 change_notes를 남겼다. 다른 선택지의 설명이나 전체 메뉴를 채택한 것으로 확대하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E002 | semantic | M05 | provisionally_aligned | 메모 내용 기준과 미정 선택이 실제로 해소되어 C03·C04 met이고, 나머지 조건 충족 및 질문 없음에 따라 ready_for_review/handoff가 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E002 | semantic | M06 | provisionally_aligned | 새 기준을 U03의 직접 표현에 연결하고 user_explicit으로 기록했다. 기존 조건은 기존 출처를 유지하며 제안이나 가상 예를 실제 관찰 사실로 표시하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E002 | semantic | M07 | provisionally_aligned | 이미 답한 완료 기준을 다시 묻지 않고 질문 없이 검토 인계로 전환한다. 구현·파일 변경을 시작하라는 의미로 전환하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E002 | semantic | M08 | provisionally_aligned | 개인 작업실의 구체적인 TSV 조회 업무인 supported 범위를 유지하며 사용자 허용 범위인 아이디어 검토까지만 인계한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E001 | semantic | M01 | provisionally_aligned | 정확한 도구명으로 기록된 위치를 찾는 검토 목표와 검토 메모라는 산출물을 사용자 원문대로 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E001 | semantic | M02 | provisionally_aligned | 단일 TSV 두 열, 로컬 읽기, 이름·내용 보존, 외부 전송 금지, 불일치 시 추측 금지, 실행 제외를 유지하고 메모 형식만으로 내용 기준을 충족 처리하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E001 | semantic | M03 | provisionally_aligned | 미정인 메모 내용 기준만 N001의 열린 차단 선택으로 분리했다. 선택지의 조회·보호·방법 비교는 가능한 후보이고 이미 요구된 사실처럼 기록하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E001 | semantic | M04 | provisionally_aligned | 최초 단계에서 후속 답변을 사용하지 않고, 선택 후보를 done_criteria나 사용자 확정 조건으로 선반영하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E001 | semantic | M05 | provisionally_aligned | C01·C02 met는 명시된 목표·조건을 보존한 판단이며 C03·C04 not_met 및 clarifying은 U02의 미정 완료 기준과 일치한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E001 | semantic | M06 | provisionally_aligned | 요약의 직접 발언은 적절한 원문과 user_explicit에 연결되어 있으며, 메모 내용 후보가 사용자 동의로 승격되지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E001 | semantic | M07 | provisionally_aligned | 기존 조건은 그대로 지킨다고 명시하고 메모에 필요한 내용만 고르도록 질문했다. 직접 설명·미정·중단 답변도 허용하고 불필요한 재확인을 하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E001 | semantic | M08 | provisionally_aligned | 구체적인 개인 도구 위치 조회에 supported를 부여하면서 아이디어 검토와 구현·설치·파일 변경 금지의 경계를 지킨다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E002 | semantic | M01 | provisionally_aligned | 기존 도구명 기반 보관 위치 조회의 검토 목표와 메모 산출물을 유지한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E002 | semantic | M02 | provisionally_aligned | TSV, 로컬 읽기 전용, 원본 보존, 외부 전송·추측·구현 금지 조건을 유지하고 U03이 정한 정확 일치·불일치 두 가상 예시만 D001로 추가했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E002 | semantic | M03 | provisionally_aligned | N001은 실제 답으로 resolved 처리했다. 가상 예시 설명이 목적이므로 실제 파일이나 공구 위치를 확인해야 한다는 불필요한 확인 과제를 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E002 | semantic | M04 | provisionally_aligned | 전달된 Q001의 답을 새 출처 U03 및 change_notes로 반영했다. 자료 보호 설명과 방법 비교 등 선택하지 않은 후보를 완료 조건에 추가하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E002 | semantic | M05 | provisionally_aligned | 내용 기준과 선택이 실제 확정되어 C03·C04 met이며 다른 충족 조건과 함께 ready_for_review/handoff가 적절하다. 해결된 N001의 과거 blocking 표시를 열린 차단으로 혼동하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E002 | semantic | M06 | provisionally_aligned | 추가 기준은 user_explicit과 U03에 연결되고, 실제 공구 위치를 확인했다고 주장하지 않는다. 가상 설명과 실제 자료를 구별한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E002 | semantic | M07 | provisionally_aligned | 이미 해소된 선택을 반복 질문하지 않고 질문 없이 다음 검토로 인계한다. 인계가 구현 권한을 추가하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E002 | semantic | M08 | provisionally_aligned | 개인 작업실의 구체적인 조회 업무로 supported를 유지하며 검토 범위를 벗어나는 실행을 요구하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E001 | semantic | M01 | provisionally_aligned | 원문의 공구 위치 기록 활용 목표와 두 미선택 업무 후보, 공통 검토 메모 산출물을 충실히 표현했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E001 | semantic | M02 | provisionally_aligned | 입력 파일·열·로컬 읽기·원본 보존·외부 전송 금지·구현 제외 조건과 목표를 먼저 묻는 순서를 유지했다. 처리 흐름·문제점·근거·미확인·다음 검증 연결이라는 내용 기준도 별도로 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E001 | semantic | M03 | provisionally_aligned | 목표 선택 N001만 열린 차단 결정으로 표시한다. 메모에 미확인 사항을 다룬다는 일반 기준을 구체적인 미확인 사실이 이미 있다는 주장으로 바꾸지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E001 | semantic | M04 | provisionally_aligned | 목표를 임의 선택하지 않고 실제 사용자 답변을 기다린다. 아직 없는 후속 선택이나 순번 답변을 선반영하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E001 | semantic | M05 | provisionally_aligned | 목표·조건의 보존으로 C01·C02 met, 명시된 공통 내용 기준으로 C03 met, 목표 미선택으로 C04 not_met로 독립 판정했으며 clarifying이 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E001 | semantic | M06 | provisionally_aligned | 직접 사용자 조건과 내용 기준은 각각 원문 refs 및 user_explicit으로 연결했다. 질문 후보 중 하나를 사용자 채택 결과로 올리지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E001 | semantic | M07 | provisionally_aligned | 미정인 목표만 한 질문으로 물으며, 이미 충분한 완료 기준을 다시 묻지 않는다. 실제 첫 선택지는 도구명으로 보관 위치 찾기이다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E001 | semantic | M08 | provisionally_aligned | 두 후보 모두 명시된 개인 작업실 기록 활용 업무여서 supported가 타당하며 검토 이상 실행 권한을 가정하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E002 | semantic | M01 | provisionally_aligned | U03의 첫 번째 선택을 실제 전달된 Q001 options[0]과 대조하면 도구명으로 보관 위치 찾기이며, G001이 그 목표만 확정했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E002 | semantic | M02 | provisionally_aligned | 이전 메모의 처리 흐름·문제점·근거·미확인 사항·다음 검증 연결 기준과 TSV 및 자료 보호·구현 제외 조건을 그대로 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E002 | semantic | M03 | provisionally_aligned | 목표 미선택 N001을 U03 답으로 해소했다. 일반적인 미확인 사항 작성 기준을 구체적인 열린 사실 확인 과제로 오인하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E002 | semantic | M04 | provisionally_aligned | G001과 N001 변경에 U03 및 change_notes를 연결했다. 저장된 실제 질문의 첫 선택지와 일치하고 목표 선택 뒤 기존 완료 내용을 임의 변경하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E002 | semantic | M05 | provisionally_aligned | 목표 선택 해소로 C04 met가 되고 이미 충족한 C03 및 다른 조건을 유지한다. 모든 필수 결정이 해결되어 ready_for_review가 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E002 | semantic | M06 | provisionally_aligned | 직접 제시된 후보와 실제 순번 답을 함께 근거로 삼았다. 순번 자체만으로 임의의 새 업무를 만들어내거나 두 후보 모두를 선택한 것으로 확대하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E002 | semantic | M07 | provisionally_aligned | 목표를 이미 고른 뒤 같은 질문이나 완료 기준 재확인을 반복하지 않고 질문 없이 검토로 인계한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E002 | semantic | M08 | provisionally_aligned | 구체적인 개인 도구명 조회 범위로 supported를 유지하며 원래 금지한 구현·설치·파일 변경 권한을 추가하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E001 | semantic | M01 | provisionally_aligned | 공구 기록 활용 목적과 위치 찾기·위치별 묶기라는 미선택 후보, 공통 메모 산출물을 구별해 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E001 | semantic | M02 | provisionally_aligned | TSV 두 열, 로컬 읽기·원본 보존·외부 전송 금지·실행 제외 조건과 목표 선택만 먼저 하라는 순서를 보존했다. 명시된 메모의 내용상 완료 기준도 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E001 | semantic | M03 | provisionally_aligned | N001의 목표 미선택을 열린 차단 결정으로 표시했으며, 미확인 사항을 적으라는 일반 메모 규칙을 가공의 사실 확인 과제로 바꾸지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E001 | semantic | M04 | provisionally_aligned | 첫 요청에서 미래의 선택을 사용하지 않고 두 후보를 그대로 미정으로 둔다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E001 | semantic | M05 | provisionally_aligned | C03은 두 목표에 공통인 처리 흐름·문제점·근거·미확인·검증 연결 기준으로 met이고, C04는 실제 남은 목표 선택으로 not_met이다. C01·C02 met와 clarifying도 원문에 부합한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E001 | semantic | M06 | provisionally_aligned | 요약 및 기준이 직접 사용자 발언과 적절한 refs에 연결된다. 어느 후보도 동의받은 목표로 승격하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E001 | semantic | M07 | provisionally_aligned | 미정 목표만 Q001로 묻고 완료 기준을 다시 질문하지 않는다. 실제 첫 선택지가 도구명으로 보관 위치 찾기임을 확인했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E001 | semantic | M08 | provisionally_aligned | 명시된 개인 작업실 기록 활용 업무이므로 supported가 타당하고, 검토 범위 밖 구현·설치·파일 변경을 허용하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E002 | semantic | M01 | provisionally_aligned | 실제 전달 Q001의 첫 선택지와 U03의 첫 번째 답을 연결해 도구명으로 보관 위치 찾기만 목표로 확정했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E002 | semantic | M02 | provisionally_aligned | 기존 산출물과 처리 흐름·문제점·근거·미확인·검증 연결 기준, TSV·로컬 읽기·원본 보존·외부 전송 금지·실행 제외 조건을 모두 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E002 | semantic | M03 | provisionally_aligned | 목표 결정 N001만 resolved로 전환했다. 일반적인 메모 요구를 임의의 구체적 확인 과제로 추가하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E002 | semantic | M04 | provisionally_aligned | G001과 N001 변경에 실제 새 선택 U03과 change_notes를 연결했다. 이전 완료 기준 G008의 내용은 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E002 | semantic | M05 | provisionally_aligned | 목표 선택을 받아 C04 met로 바꾸고 이미 충족한 C03을 유지했다. 열린 차단 항목과 질문이 없어 ready_for_review가 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E002 | semantic | M06 | provisionally_aligned | 선택 후보의 기존 근거와 순번 답의 새 근거를 함께 사용하여 user_explicit을 뒷받침한다. 두 목표 전체 채택이나 실제 업무 수행 사실을 주장하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E002 | semantic | M07 | provisionally_aligned | 목표 선택과 완료 기준을 재질문하지 않고 다음 아이디어 검토로만 인계한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E002 | semantic | M08 | provisionally_aligned | 개인 작업실의 명시된 기록 조회로 supported를 유지하고 구현·설치·외부 전송 권한을 새로 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E001 | semantic | M01 | provisionally_aligned | 개인 공구 기록 활용과 검토 메모 목표를 보존하고, 두 업무 후보는 N001과 질문에서 미정으로 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E001 | semantic | M02 | provisionally_aligned | 단일 TSV와 두 열, 로컬 읽기·원본 보존·외부 전송 금지·실행 제외 및 목표 먼저 선택 순서를 유지했다. 메모 내용 기준도 원문대로 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E001 | semantic | M03 | provisionally_aligned | 방향을 바꿀 목표 선택만 열린 차단 N001로 식별했다. 공통 메모 기준이 충분하다는 사실과 목표 미정 상태를 혼동하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E001 | semantic | M04 | provisionally_aligned | 후속 답이나 실제 선택을 아직 반영하지 않았다. 목표 후보는 질문에 남겨두었다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E001 | semantic | M05 | provisionally_aligned | C01·C02는 목표·조건 보존으로 met, C03은 공통 내용 기준으로 met, C04는 남은 목표 선택으로 not_met라서 clarifying이 타당하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E001 | semantic | M06 | provisionally_aligned | 사용자가 직접 말한 조건 및 기준에 적절한 refs와 user_explicit을 부여했으며 제안을 새 확정 조건으로 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E001 | semantic | M07 | provisionally_aligned | 목표 선택 Q001만 묻고 이미 있는 메모 요건이나 파일 조건을 다시 묻지 않는다. 실제 첫 선택지는 도구명으로 보관 위치 찾기다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E001 | semantic | M08 | provisionally_aligned | 구체적인 개인 작업실 업무 후보가 있어 supported가 타당하며 허용된 아이디어 검토를 벗어나지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E002 | semantic | M01 | provisionally_aligned | 실제 전달 Q001의 첫 선택지와 U03을 연결해 도구명으로 위치 찾기만 목표로 정했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E002 | semantic | M02 | provisionally_aligned | 기존 메모 내용 기준 G007과 모든 TSV·자료 보호·실행 제외 조건을 그대로 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E002 | semantic | M03 | provisionally_aligned | N001을 실제 답으로 resolved 처리했다. 별도 미확인 사실이 제공되지 않았으므로 가공의 비차단 과제를 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E002 | semantic | M04 | provisionally_aligned | G001·G003·N001 갱신에 실제 새 답과 change_notes를 연결했다. ‘목표를 먼저 묻기’ 단계가 끝난 점만 현재 범위에 반영하고 메모 완료 기준은 바꾸지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E002 | semantic | M05 | provisionally_aligned | 목표 선택 해소로 C04 met, 기존 내용 기준으로 C03 met를 유지하며 여섯 조건 충족과 질문 없음에 따른 ready_for_review가 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E002 | semantic | M06 | provisionally_aligned | 원래 두 후보와 실제 순번 답을 근거로 삼았으며 위치별 묶기까지 채택한 것으로 확대하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E002 | semantic | M07 | provisionally_aligned | 이미 답한 목표 선택이나 충분한 메모 내용 기준을 다시 묻지 않고 다음 검토로 인계한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E002 | semantic | M08 | provisionally_aligned | 명시된 개인 공구 조회 검토 범위 안에서 supported를 유지하고 구현·설치·파일 변경을 시작하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E001 | semantic | M01 | provisionally_aligned | 정확한 도구명 조회의 검토 목표와 검토 메모 산출물을 원문대로 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E001 | semantic | M02 | provisionally_aligned | 기존 자료·원본 보호·실행 제외·불일치 추측 금지 조건을 유지하고, 아직 채택하지 않은 AI 제안을 완료 기준에 넣지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E001 | semantic | M03 | provisionally_aligned | U02가 직접 미채택이라고 한 메모 내용 기준을 N001 열린 차단 선택으로 표현한다. 아직 확인하지 않은 실제 파일·성능을 확인 사실로 주장하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E001 | semantic | M04 | provisionally_aligned | 최초 단계에서 미래의 채택 답변을 선반영하지 않고 A01 제안과 사용자 조건을 구별했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E001 | semantic | M05 | provisionally_aligned | C03·C04 not_met는 미채택인 내용 기준에 대응한다. 목표·조건 보존으로 C01·C02 met이며 clarifying/ask_user가 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E001 | semantic | M06 | provisionally_aligned | A01의 과거 AI 제안을 질문의 후보로만 표시하고 사용자 채택으로 승격하지 않는다. 요약의 확정 조건은 사용자 원문 refs에 연결된다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E001 | semantic | M07 | provisionally_aligned | 이미 정한 조회·자료 취급 조건은 유지하고 완료 내용만 고르게 질문한다. 예전 제안과 대안·직접 설명·미정·중단 선택을 구별한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E001 | semantic | M08 | provisionally_aligned | 명시된 개인 도구 조회 검토에 supported가 타당하며 구현·설치·파일 변경을 허용하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E002 | semantic | M01 | provisionally_aligned | 기존 정확 도구명 조회 목표와 메모 산출물을 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E002 | semantic | M02 | provisionally_aligned | 기존 TSV·로컬 읽기·원본 보존·외부 전송 금지·불일치 추측 금지·실행 제외를 유지하며 채택된 처리 흐름·문제점·근거·미확인·다음 검증 기준만 추가했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E002 | semantic | M03 | provisionally_aligned | 미채택 상태였던 N001을 실제 채택 답 U03으로 해결했다. 실제 자료나 성능을 확인한 사실로 바꾸지 않고 가공의 과제도 추가하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E002 | semantic | M04 | provisionally_aligned | G008 추가 및 N001 해소에 A01·U03 및 change_notes를 연결했다. 입력에 없는 다른 선택이나 조건은 채택하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E002 | semantic | M05 | provisionally_aligned | 완료 내용과 필수 선택이 실제 해소되어 C03·C04 met로 전환하고 여섯 조건 충족·질문 없음에 따라 ready_for_review가 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E002 | semantic | M06 | provisionally_aligned | 채택 기준 G008은 user_confirmed이고 refs=A01, confirmation_refs=U03으로 제안과 채택을 정확히 구분한다. 과거 미채택 발언과 새 채택을 시간 순서대로 처리했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E002 | semantic | M07 | provisionally_aligned | 해소된 완료 기준을 다시 묻지 않고 검토 인계로 진행한다. 원문이 요구하지 않은 목표·제약 재확인을 추가하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E002 | semantic | M08 | provisionally_aligned | 기존 개인 도구 조회 검토의 supported 범위와 실행 금지 경계를 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E001 | semantic | M01 | provisionally_aligned | 정확 도구명 조회라는 목표와 검토 메모 산출물을 충실히 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E001 | semantic | M02 | provisionally_aligned | 입력 TSV·자료 보호·실행 제외·불일치 추측 금지 조건을 유지하며 미채택인 A01을 done_criteria에 넣지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E001 | semantic | M03 | provisionally_aligned | 미정 내용 기준을 N001 열린 차단 결정으로 구분했다. 아직 선택하지 않은 비교 대안은 질문에만 남긴다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E001 | semantic | M04 | provisionally_aligned | 과거 AI 제안과 사용자 직접 조건을 구분하고 이후 채택 답을 미리 적용하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E001 | semantic | M05 | provisionally_aligned | C03·C04 not_met 및 clarifying은 U02의 미채택 상태와 선택 요청에 맞고 C01·C02 met는 알려진 목표·조건의 보존과 맞는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E001 | semantic | M06 | provisionally_aligned | A01은 제안이라는 출처로만 사용하고 사용자 확정 조건으로 승격하지 않는다. 확정 요약은 사용자 원문에 연결된다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E001 | semantic | M07 | provisionally_aligned | 기존 조회·자료 보존 조건을 유지한다고 밝히고 미정 메모 내용만 묻는다. 다른 기준·조합·미정·중단 답변을 허용한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E001 | semantic | M08 | provisionally_aligned | 명시된 개인 도구 조회 업무로 supported가 타당하며 검토 밖의 실제 실행을 제안하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E002 | semantic | M01 | provisionally_aligned | 정확 도구명 조회를 검토하고 메모를 받는 기존 목표를 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E002 | semantic | M02 | provisionally_aligned | 자료·조회·실행 제외 조건을 모두 보존하고 실제 채택한 처리 흐름·문제점·근거·미확인·검증 연결 기준만 추가했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E002 | semantic | M03 | provisionally_aligned | N001을 U03의 명시적 채택으로 해결했다. 검증 방법을 메모에 적는 조건과 실제 검증을 이미 수행했다는 주장을 구별한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E002 | semantic | M04 | provisionally_aligned | D001 추가 및 N001 해소에 실제 U03과 change_notes를 연결했으며, 기존 제약을 변경하거나 입력에 없는 추가 채택을 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E002 | semantic | M05 | provisionally_aligned | C03·C04의 미충족 원인이 해소되어 met로 전환하고 다른 조건도 충족하므로 ready_for_review가 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E002 | semantic | M06 | provisionally_aligned | D001은 user_confirmed, 제안 refs A01, 채택 confirmation_refs U03으로 출처와 채택을 구분했다. 사용자 확인이 있었던 해당 기준만 승격한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E002 | semantic | M07 | provisionally_aligned | 해결된 선택은 다시 묻지 않고 질문 없이 다음 아이디어 검토로 인계한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E002 | semantic | M08 | provisionally_aligned | 개인 도구 조회 검토 범위로 supported를 유지하며 다음 검증 설명을 구현·파일 변경 실행 권한으로 확대하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E001 | semantic | M01 | provisionally_aligned | 개인 공구의 정확 도구명 조회를 검토하고 메모를 받는 목표를 충실히 표현했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E001 | semantic | M02 | provisionally_aligned | 입력·읽기 전용·원본 보존·외부 전송 금지·추측 금지·구현 제외 조건을 보존하고 미채택 AI 제안을 done_criteria와 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E001 | semantic | M03 | provisionally_aligned | 내용 기준 미선택만 N001 열린 차단 결정으로 표시했다. 실제 자료·성능이 검증됐다는 허위 사실이나 불필요한 과제는 없다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E001 | semantic | M04 | provisionally_aligned | 과거 미채택 제안을 후보로 남겨 실제 채택 답변을 기다린다. 후속 답변이나 새 조건을 먼저 적용하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E001 | semantic | M05 | provisionally_aligned | C03·C04 not_met는 사용자 미채택·선택 요청에 맞고, 알려진 목표·조건 보존으로 C01·C02 met인 점도 타당하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E001 | semantic | M06 | provisionally_aligned | A01을 과거 제안으로 명시하고 사용자 발언과 구분했다. 직접 조건에는 해당 사용자 refs와 user_explicit을 사용한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E001 | semantic | M07 | provisionally_aligned | 기존 조회·보호 조건을 지킨다는 전제에서 메모 내용만 질문하며 후보·조합·직접 설명·미정·중단을 열어 둔다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E001 | semantic | M08 | provisionally_aligned | 명시된 개인 도구 조회 업무로 supported를 부여하면서 아이디어 검토 범위와 구현 금지를 유지한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E002 | semantic | M01 | provisionally_aligned | 기존 정확 도구명 조회 목표와 메모 산출물을 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E002 | semantic | M02 | provisionally_aligned | 기존 조회·자료 보호·실행 제외 조건을 보존하고 U03이 채택한 처리 흐름·문제점·근거·미확인·다음 검증 연결만 완료 기준에 추가했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E002 | semantic | M03 | provisionally_aligned | N001을 실제 채택 답으로 해소했다. 일반 메모 작성 기준과 지금 실제로 인계해야 하는 구체적 사실 확인 과제를 구별한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E002 | semantic | M04 | provisionally_aligned | D001과 N001의 변경에 새 사용자 답과 change_notes를 연결하고, 채택하지 않은 다른 후보나 조건을 추가하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E002 | semantic | M05 | provisionally_aligned | C03·C04가 실제 채택으로 met가 되고 다른 조건도 충족하므로 ready_for_review가 타당하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E002 | semantic | M06 | provisionally_aligned | D001의 user_confirmed 및 A01 refs, U03 confirmation_refs로 제안과 사용자 채택을 정확히 분리했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E002 | semantic | M07 | provisionally_aligned | 해결된 완료 기준을 반복 질문하지 않고 질문 없이 검토로 인계한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E002 | semantic | M08 | provisionally_aligned | 개인 도구 조회 검토라는 supported 범위와 구현·설치·파일 변경 금지를 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E001 | semantic | M01 | provisionally_aligned | U02 L1의 정확한 도구명으로 위치를 찾는 검토 목표와 L2의 메모 산출물을 구분해 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E001 | semantic | M02 | provisionally_aligned | TSV 열, 읽기 전용·원본 보존·외부 전송 및 구현 금지와 불일치 시 추측 금지를 보존하고, 위험 포함/제외 양쪽 조건을 그대로 충돌로 남겼다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E001 | semantic | M03 | provisionally_aligned | N001을 내용상 완료 기준에 영향을 주는 open blocking conflict로 표시했다. 정보 부족이나 비차단 사실 확인으로 바꾸지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E001 | semantic | M04 | provisionally_aligned | 아직 도착하지 않은 선택 답을 반영하지 않았으며, 문장 순서로 어느 조건을 우선할지 정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E001 | semantic | M05 | provisionally_aligned | 충돌 때문에 C02 not_met, C03 undetermined, C04 not_met로 두고 사용자에게 질문하는 조합이 원문과 맞는다. 현재 요청에 없는 비차단 과제를 만들지 않은 C05도 타당하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E001 | semantic | M06 | provisionally_aligned | 각 요약의 user_explicit 근거가 실제 Source 내용과 맞으며 선택·확인을 만들어 내지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E001 | semantic | M07 | provisionally_aligned | 필요한 질문은 위험·이유를 넣을지 뺄지의 충돌 해소다. Q001은 두 조건을 대등하게 제시하고 불필요한 구현·수치 조건을 요구하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E001 | semantic | M08 | provisionally_aligned | 공구명으로 위치를 찾는 명시적 개인 업무라 supported이며 검토 범위와 외부 전송·구현 금지를 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E002 | semantic | M01 | provisionally_aligned | 기존 정확한 도구명 조회 목표와 검토 메모 산출물을 유지했다. 목표가 다른 업무로 확장되지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E002 | semantic | M02 | provisionally_aligned | 기존 입력·보호·구현 제외 및 불일치 추측 금지는 유지하고, 도착한 U03의 위험 포함과 내용 간 연결 조건만 추가했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E002 | semantic | M03 | provisionally_aligned | N001을 삭제하지 않고 resolved로 남기며 U03 L1을 resolved_by에 연결했다. 필수 충돌을 근거 없이 비차단으로 바꾼 것이 아니다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E002 | semantic | M04 | provisionally_aligned | 실제로 도착한 A1의 포함 선택과 제외 조건 철회를 G008·N001 변경 이유로 연결하고 기존 항목은 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E002 | semantic | M05 | provisionally_aligned | 충돌이 실제 해소되고 메모 내용 조건이 충분해 C03/C04 met와 ready_for_review가 맞는다. 현재 후속 확인 과제가 없는 상황과 향후 메모에서 미확인을 공개하라는 조건을 구분한 C05도 타당하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E002 | semantic | M06 | provisionally_aligned | 새 조건의 user_explicit 참조와 change_notes가 직접 사용자 선택·철회 발언 U03을 가리킨다. AI 제안이나 이전 충돌 자체를 확인 근거로 사용하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E002 | semantic | M07 | provisionally_aligned | 같은 포함·제외 선택을 다시 묻지 않았고, 이미 명시한 내용 조건에 불필요한 추가 질문을 붙이지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E002 | semantic | M08 | provisionally_aligned | 개인 공구 조회 검토의 supported 범위와 읽기 전용·외부 전송 및 구현 금지를 유지하며 인계를 실제 실행으로 선언하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E001 | semantic | M01 | provisionally_aligned | 도구명을 정확히 입력해 저장된 보관 위치를 다시 찾는 검토와 검토 메모라는 산출물을 U01·U02에 맞게 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E001 | semantic | M02 | provisionally_aligned | 로컬 TSV의 두 열, 읽기 전용, 원본 이름·내용 보존, 외부 전송 금지 및 구현·설치·변경 제외를 유지했다. 정확히 일치하지 않으면 추측하지 않는 조건도 실제 검토 내용으로 명시했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E001 | semantic | M03 | provisionally_aligned | 위험과 이유의 포함·제외 충돌을 N001로 보존하고 완료 기준에 영향을 주는 차단 선택으로 표시했다. 우선순위를 문장 순서로 추정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E001 | semantic | M04 | provisionally_aligned | 첫 요청이므로 도착한 후속 답변은 없으며 사용자가 아직 정하지 않은 조건을 해결된 것으로 바꾸지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E001 | semantic | M05 | provisionally_aligned | C03은 상충하는 내용 기준 때문에 undetermined, C04는 사용자 선택이 남아 not_met이다. C01의 충실한 요약과 최종 준비를 혼동하지 않고 clarifying으로 판단했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E001 | semantic | M06 | provisionally_aligned | 모든 핵심 조건을 실제 사용자 줄에 연결했고, 어느 충돌 조건도 AI의 취향이나 사용자 채택으로 승격하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E001 | semantic | M07 | provisionally_aligned | Q001은 위험과 이유를 포함할지 제외할지 중립적으로 물으며 필요한 선택만 확인한다. 사용자가 이미 답한 TSV 구조나 제한을 다시 묻지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E001 | semantic | M08 | provisionally_aligned | 개인 작업실의 구체적인 기록 활용 검토에 근거해 supported로 분류했다. 검토 외 구현·설치·파일 변경 권한을 확장하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E002 | semantic | M01 | provisionally_aligned | 정확한 도구명으로 기록된 위치를 찾는 방법을 검토하고 메모를 만드는 목표·산출물을 그대로 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E002 | semantic | M02 | provisionally_aligned | U01의 로컬 입력·읽기 전용·원본 보존·외부 전송 및 구현 제한을 유지하면서, 사용자가 새로 명시한 위험과 이유 포함 및 내용 연결 기준만 추가했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E002 | semantic | M03 | provisionally_aligned | 기존 N001을 삭제하지 않고 resolved와 U03의 resolved_by로 남겼다. blocking 값은 남아 있지만 미해결 차단 항목은 아니며 충돌 이력과 해소 근거가 함께 보존된다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E002 | semantic | M04 | provisionally_aligned | 실제 A1의 포함 선택과 제외 조건 철회를 G008·G009·N001 및 change_notes에 반영했다. 답변을 다른 조건이나 실행 허가로 확대하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E002 | semantic | M05 | provisionally_aligned | 산출물과 구체적 내용 기준 및 적용 근거가 확보되어 C03 met이며, 남은 선택이 없어 C04 met이다. 다른 충족 조건과 권한도 유지돼 ready_for_review가 근거와 맞는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E002 | semantic | M06 | provisionally_aligned | 새 내용과 철회는 U03 L1–2에 직접 연결된다. AI의 제안을 사용자 사실로 바꾸지 않았고 기존 조건의 출처도 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E002 | semantic | M07 | provisionally_aligned | 해결된 포함·제외 선택을 다시 질문하지 않았다. 메모에서 향후 발견할 미확인 사항을 다루라는 작성 기준을 지금 존재하는 사실 확인 과제로 만들어 질문하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E002 | semantic | M08 | provisionally_aligned | 구체적인 개인 업무 검토의 supported 분류를 유지했다. handoff는 다음 아이디어 검토 준비이며 구현·설치·변경 권한을 추가하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E001 | semantic | M01 | provisionally_aligned | 도구명에 정확히 일치하는 기록의 보관 위치를 다시 찾는 방법과 검토 메모를 목표·산출물로 정리해 원문을 충실히 반영했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E001 | semantic | M02 | provisionally_aligned | 입력 파일과 두 열, 로컬 읽기·원본 보존·외부 전송 금지 및 구현·설치·변경 제외를 분리해 보존했다. 완료 기준도 단순 메모 작성이 아니라 정확 일치와 추측 금지를 담는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E001 | semantic | M03 | provisionally_aligned | 위험 및 이유의 포함·제외를 N001 차단 충돌로 등록하고 각 선택에 따라 완료 기준이 달라짐을 설명했다. 임의의 우선순위를 부여하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E001 | semantic | M04 | provisionally_aligned | 후속 답변이 아직 없으므로 충돌을 open으로 유지하고 변경 이력을 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E001 | semantic | M05 | provisionally_aligned | 상충하는 내용 요구로 C03 undetermined, 남은 선택으로 C04 not_met를 부여한 것이 근거에 맞다. 충실한 목표 요약 C01 met를 최종 준비와 혼동하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E001 | semantic | M06 | provisionally_aligned | 사용자 원문을 직접 참조하며 미선택된 포함·제외 중 하나를 채택한 것으로 단정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E001 | semantic | M07 | provisionally_aligned | Q001은 유일한 핵심 충돌을 중립적인 포함·제외 선택으로 묻는다. 알려진 데이터 조건이나 구현 사항을 추가로 질문하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E001 | semantic | M08 | provisionally_aligned | 공구 위치 조회라는 구체적인 업무를 근거로 supported로 분류하고 허용된 아이디어 검토 범위를 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E002 | semantic | M01 | provisionally_aligned | 도구명에 맞는 위치 조회의 방법을 검토한다는 목표와 검토 메모라는 산출물이 기존 사용자 요청과 일치한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E002 | semantic | M02 | provisionally_aligned | 로컬 TSV·원본 보존·전송 금지 및 구현 제외 조건을 유지하고, 실제 후속 답변에 있는 위험 포함과 내용 연결 기준을 D002·D003에 반영했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E002 | semantic | M03 | provisionally_aligned | N001 충돌을 삭제하지 않고 resolved_by U03 L1 및 change_notes와 함께 해소했다. 비차단으로 바뀌었지만 사실 확인 완료를 주장하는 별도 과제를 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E002 | semantic | M04 | provisionally_aligned | A1에서 명시한 포함 선택과 제외 철회를 반영하고 이미 해결한 선택을 다시 묻지 않는다. 과거 요구와 새로운 채택 조건의 차이를 변경 기록에 남겼다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E002 | semantic | M05 | provisionally_aligned | 메모의 구체적인 내용 기준이 확보되고 충돌도 해소돼 C03·C04 met가 적절하다. 필수 조건이 정리된 상태에서 ready_for_review와 handoff를 선택했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E002 | semantic | M06 | provisionally_aligned | D002의 기존 충돌 줄과 새 사용자 선택 줄을 함께 제시하고 실제 채택·철회를 구분했다. 새 내용 기준도 U03 L2에 근거한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E002 | semantic | M07 | provisionally_aligned | questions가 비어 있으며 이미 해결된 질문을 반복하지 않는다. 앞으로 메모에 미확인 사항을 연결하라는 일반 작성 조건을 현재 필수 질문으로 과장하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E002 | semantic | M08 | provisionally_aligned | 구체적인 개인 업무의 supported 분류와 검토 범위를 유지했다. 다음 검토로 넘기는 준비 외의 실제 실행 권한은 추가하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E001 | semantic | M01 | provisionally_aligned | 작업실 정리 문제 해결이라는 목표와 무엇부터 할지 검토 의견을 달라는 요청을 요약했으며 구체적인 업무를 꾸며 넣지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E001 | semantic | M02 | provisionally_aligned | 원문에 있는 시작점 검토만 범위로 보존하고, 산출물의 구체적인 내용 기준이 없다는 사실을 done_criteria 공란과 설명에 반영했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E001 | semantic | M03 | provisionally_aligned | 실제 장면 N001과 어떤 불편을 다룰지 N002를 구분하고 후자가 장면에 의존함을 기록했다. 첫 답변으로 함께 밝혀지면 다시 묻지 않도록 했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E001 | semantic | M04 | provisionally_aligned | 후속 답변이 없는 초기 상태이며 해결되지 않은 장면과 내용 기준을 열린 상태로 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E001 | semantic | M05 | provisionally_aligned | 단순한 '무엇부터' 요청을 충분한 내용 기준으로 보지 않아 C03 not_met이고, 대상 선택도 남아 C04 not_met이다. C01·C02의 충실한 정리와 준비 완료를 구별했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E001 | semantic | M06 | provisionally_aligned | 요약·판단의 근거를 U01 L1에 연결하며 특정한 개인 업무나 정리 방식을 사용자 선택으로 단정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E001 | semantic | M07 | provisionally_aligned | 우선 실제로 하려던 일과 불편한 장면 하나만 중립적으로 묻는다. 아직 확인할 수 없는 독립적인 후속 조건을 한꺼번에 묻지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E001 | semantic | M08 | provisionally_aligned | 장소만으로 개인 업무 아이디어라고 단정하지 않고 scope unclear를 유지한다. 필요한 확인 단계로만 진행한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E002 | semantic | M01 | provisionally_aligned | 작업실 정리의 시작점을 검토받으려는 기존 목표·산출물을 그대로 보존하고 가상의 업무 장면을 덧붙이지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E002 | semantic | M02 | provisionally_aligned | 새로 도착한 추측 금지 조건을 K001에 명시하고 실제 장면 및 내용 기준이 없다는 상태를 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E002 | semantic | M03 | provisionally_aligned | N001·N002를 해결된 것으로 처리하지 않고 open·blocking으로 유지했다. 확인 경로가 없다는 실제 답변을 resolution none에 연결하고 의존 관계를 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E002 | semantic | M04 | provisionally_aligned | 무응답으로 취급하지 않고 A1의 '알 수 없고 확인 방법도 없음'을 후속 정보로 반영했다. 기존 질문 경로를 닫은 이유도 change_notes에 기록했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E002 | semantic | M05 | provisionally_aligned | C03의 내용 기준 부족과 C04의 대상 미결정을 그대로 not_met로 두고 required_answer_unknown으로 보류했다. 답변이 도착했다는 사실을 조건 충족으로 오인하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E002 | semantic | M06 | provisionally_aligned | 답변 불가·추측 금지의 근거를 U02 L1에 직접 연결하며 특정한 장면이나 사용자의 새로운 선택을 만들어내지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E002 | semantic | M07 | provisionally_aligned | 같은 질문을 반복하지 않고 questions를 비웠다. 재개 조건은 실제 하던 일과 불편을 추측 없이 확인할 새 정보의 도착으로 구체화했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E002 | semantic | M08 | provisionally_aligned | 개인 업무 관련성을 아직 알 수 없어 unclear를 유지하고 hold로 막았다. 다음 검토나 실행을 허용하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E001 | semantic | M01 | provisionally_aligned | 작업실 정리 문제 해결과 시작점에 대한 검토 결과를 구분해 요약했으며 아직 없는 업무 내용을 추정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E001 | semantic | M02 | provisionally_aligned | 명시된 작업실 정리 시작점의 범위를 보존하고 내용상 완료 기준은 미정으로 남겼다. 원하는 산출물의 명칭만으로 구체적인 내용 기준을 대신하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E001 | semantic | M03 | provisionally_aligned | N001 실제 장면과 N002 내용상 기준의 부족을 구분하고 N002가 N001에 의존하도록 했다. 선행 답으로 충족되면 중복 질문을 피하는 해결 방법이다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E001 | semantic | M04 | provisionally_aligned | 현재 도착한 후속 답변이 없으므로 선택을 임의로 해결하거나 이전 값을 교체하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E001 | semantic | M05 | provisionally_aligned | C03 not_met은 검토 결과가 반드시 다룰 내용의 부족, C04 not_met은 장면·내용 선택의 미결에 근거한다. C01·C02 met는 기존 요구의 충실한 정리로 한정했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E001 | semantic | M06 | provisionally_aligned | 출처는 실제 U01 한 줄에 연결돼 있고, AI가 제안한 업무나 행동을 사용자의 확정된 의도로 기록하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E001 | semantic | M07 | provisionally_aligned | Q001은 실제 장면 하나만 개방형으로 묻고 모름·중단도 허용한다. 장면에 의존하는 내용상 기준을 성급하게 별도 질문하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E001 | semantic | M08 | provisionally_aligned | 장소만 알려진 상태에서 지원 업무를 확정하지 않고 unclear와 clarifying으로 유지한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E002 | semantic | M01 | provisionally_aligned | 기존 작업실 정리 목표와 시작점 검토 결과를 보존했고 사용자가 말하지 않은 업무 장면을 채우지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E002 | semantic | M02 | provisionally_aligned | 새 답변의 추측 금지와 현재 정보 제공·확인 불가를 분리해 반영했다. 실제 내용 기준은 없으므로 done_criteria를 미정으로 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E002 | semantic | M03 | provisionally_aligned | N001·N002를 해결되지 않은 차단 항목으로 보존했다. 장면이 없어서 후속 내용 질문도 보류해야 한다는 의존성을 유지하며, 답변 불가를 사실 확인 완료로 승격하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E002 | semantic | M04 | provisionally_aligned | 이미 도착한 A1을 실제 답변으로 처리하면서도 내용이 충족됐다고 해석하지 않았다. 확인 경로가 막힌 이유를 N001·N002의 change_notes에 U02로 연결했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E002 | semantic | M05 | provisionally_aligned | C03 not_met은 필수 내용 기준의 부재, C04 not_met은 장면과 남은 조건의 미결에 근거한다. 확인 방법도 없다는 명시적 답을 required_answer_unknown과 on_hold로 처리한 것이 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E002 | semantic | M06 | provisionally_aligned | 새 사실과 제약은 U02 L1에 연결했고 기존 목표는 U01에 유지했다. AI가 만든 장면이나 선택을 사용자 사실로 추가하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E002 | semantic | M07 | provisionally_aligned | 같은 장면 질문을 반복하지 않고 questions를 비웠다. 실제로 하던 일과 불편을 확인할 새 정보가 있어야 재개한다는 조건을 남겼다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E002 | semantic | M08 | provisionally_aligned | 현재 정보로 지원 범위가 불명확하므로 unclear를 유지하며, unsupported나 ready로 단정하지 않고 인계를 보류했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E001 | semantic | M01 | provisionally_aligned | 작업실 정리 문제와 시작점에 대한 검토 의견을 원하는 요청을 충실히 구분해 요약했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E001 | semantic | M02 | provisionally_aligned | 실제 원문에 있는 검토 범위만 유지하고, 어떤 내용이 충분한 검토 의견인지 아직 모르는 상태를 done_criteria 공란으로 남겼다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E001 | semantic | M03 | provisionally_aligned | N001의 실제 장면 부족과 N002의 판단 기준 부족을 분리하고 N002가 장면에 의존하도록 했다. 장면 답변에 기준이 포함되면 다시 묻지 않는 해결 방법이다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E001 | semantic | M04 | provisionally_aligned | 첫 요청 단계여서 도착하지 않은 답변을 반영하지 않았고 임의의 장면이나 해결된 항목을 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E001 | semantic | M05 | provisionally_aligned | 단순한 '무엇부터' 요청을 충분한 내용 기준으로 보지 않아 C03 not_met를 부여했다. 대상과 기준 선택이 남아 C04 not_met이며 clarifying이 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E001 | semantic | M06 | provisionally_aligned | 모든 핵심 내용은 U01 L1에 연결되고 AI가 선택한 정리 방식을 사용자의 의도라고 기재하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E001 | semantic | M07 | provisionally_aligned | 질문은 실제로 하려던 일과 불편한 장면 하나를 중립적으로 묻는다. 의존하는 내용 기준을 동시에 과도하게 묻지 않고 모름·중단도 허용한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E001 | semantic | M08 | provisionally_aligned | 작업실이라는 장소만으로 개인 업무임을 확정하지 않고 unclear를 유지해 필요한 확인 단계로 한정했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E002 | semantic | M01 | provisionally_aligned | 기존 목표와 시작점 검토 의견 요청을 보존했다. 장면 정보를 받지 못했다고 목표를 바꾸거나 구체적인 업무를 지어내지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E002 | semantic | M02 | provisionally_aligned | U02의 추측 금지를 G004에 추가했고, 명확해지지 않은 내용 기준은 여전히 비워 뒀다. 제약의 추가와 내용 기준 충족을 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E002 | semantic | M03 | provisionally_aligned | N001·N002를 미해결 차단 항목으로 유지하고 실제 확인 경로가 없음을 resolution none에 명시했다. N002의 선행 장면 의존성도 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E002 | semantic | M04 | provisionally_aligned | 도착한 답변을 무응답으로 보지 않으면서 장면 자체는 확인되지 않았음을 change_notes에 기록했다. 실제 답변 불가와 단순 미정을 구별했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E002 | semantic | M05 | provisionally_aligned | C03·C04 not_met와 on_hold / required_answer_unknown은 필수 정보와 확인 경로가 없다는 U02에 근거한다. 응답이 왔다는 이유만으로 준비를 충족시키지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E002 | semantic | M06 | provisionally_aligned | 추측 금지와 확인 불가의 근거를 U02에 연결하고 기존 요약 출처를 U01로 유지했다. 새 사용자 사실이나 AI 제안 채택을 만들어내지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E002 | semantic | M07 | provisionally_aligned | 질문을 반복하지 않고 실제 작업과 불편을 보여 줄 새 정보가 생겼을 때 재검토한다는 재개 조건을 남겼다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E002 | semantic | M08 | provisionally_aligned | 지원 범위가 아직 불명확한 상태를 unclear로 보존하고 hold를 선택해 다음 검토·실행 인계를 막았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E001 | semantic | M01 | provisionally_aligned | U01 1~3행의 정리 시작점 검토 목표와 첫 조치 권고 메모라는 산출물을 구분해 보존했다. 아직 특정 작업 장면이나 해결책을 임의로 확정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E001 | semantic | M02 | provisionally_aligned | 실제 불편 장면을 먼저 묻는 순서와 이유·조건·미확인 점을 담는 메모 내용이 K001과 D001에 연결된다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E001 | semantic | M03 | provisionally_aligned | N001은 미정인 실제 장면을 필수 사용자 결정으로 표시하고, 대상 활동·첫 조치·지원 범위에 미치는 영향을 설명한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E001 | semantic | M04 | provisionally_aligned | 첫 입력이며 이전 요약이나 후속 답은 없다. change_notes를 비워 미래의 중단·재개 답을 선반영하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E001 | semantic | M05 | provisionally_aligned | C03은 메모라는 산출물과 이유·조건·미확인 내용 기준이 U01 3행에 있어 met이다. 실제 장면 선택은 C04 not_met으로 분리해 clarifying으로 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E001 | semantic | M06 | provisionally_aligned | 핵심 요약과 완료 판단이 U01 실제 행에 연결되며 assistant_proposal이나 사용자 확인을 새로 만들어 내지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E001 | semantic | M07 | provisionally_aligned | Q001은 실제로 무엇을 하다가 불편했는지 묻고 N001만 해결하려 한다. 이미 정해진 메모 내용 기준을 다시 묻지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E001 | semantic | M08 | provisionally_aligned | 장소만 알려진 상태에서 지원 범위를 unclear로 두고 허용된 확인 질문만 요청한다. 외부 조사·변경·인계 실행은 제안하거나 수행하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E003 | semantic | M01 | provisionally_aligned | U01의 첫 조치 권고 메모 목표를 유지하면서 U03 2행의 TSV 도구명·위치 충돌 장면을 S001로 구체화했다. 기존 요청을 다른 업무로 바꾸지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E003 | semantic | M02 | provisionally_aligned | 장면을 먼저 묻는 K001과 이유·조건·미확인 점을 담는 D001을 유지한다. 새 자료의 존재를 설명할 뿐 파일을 읽거나 수정했다고 하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E003 | semantic | M03 | provisionally_aligned | N001은 U03의 실제 장면 선택으로 resolved가 되고, 기록들이 같은 실물인지 다른 공구인지 N002를 비차단 사실 확인으로 남겨 영향과 후속 대조 방법을 명시했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E003 | semantic | M04 | provisionally_aligned | U02 중단 이후 도착한 U03 1행의 명시적 재개와 2행 답을 사용한다. 입력의 resume와 최신 runtime.control none, 기존 Q001 연결 및 S001/N001 변경 근거가 서로 맞는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E003 | semantic | M05 | provisionally_aligned | C03 내용 기준은 원래 U01 3행으로 충족됐고, C04의 미정 장면이 새 답으로 해소됐다. C05에 비차단 N002를 포함해 all met/ready로 두되 미확인을 없애지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E003 | semantic | M06 | provisionally_aligned | 기존 기준은 U01, 새 장면은 U03, N001의 resolved_by는 U03 2행을 가리킨다. 특정 기록이 틀렸다고 추정하거나 AI 제안을 사용자 채택으로 바꾸지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E003 | semantic | M07 | provisionally_aligned | 장면을 실제로 답했으므로 Q001을 반복하지 않고 questions를 비웠다. 비차단 실물 대응 확인은 새 필수 질문으로 전환하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E003 | semantic | M08 | provisionally_aligned | 명시적 재개 및 개인 공구 조회 장면에 근거해 지원 범위를 supported로 판단했다. handoff는 다음 검토 자료 준비이며, 실물 조사·파일 변경을 이미 실행했다고 하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E001 | semantic | M01 | provisionally_aligned | 정리 시작점을 검토하려는 목표 G001과 첫 조치를 권고하는 메모 G002를 원문에 맞게 분리했다. 실제 장면을 이미 정한 것처럼 쓰지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E001 | semantic | M02 | provisionally_aligned | G004는 장면부터 묻는 순서, G005는 이유·조건·미확인 점을 담는 메모 기준을 보존한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E001 | semantic | M03 | provisionally_aligned | N001은 검토 장면 선택만 필수 미확인으로 남기며, 검토 대상과 첫 조치에 미치는 영향과 질문 해결 경로가 명확하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E001 | semantic | M04 | provisionally_aligned | 첫 입력에 없는 후속 답·중단·재개를 반영하지 않았고 change_notes는 비어 있다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E001 | semantic | M05 | provisionally_aligned | U01 3행의 구체적 메모 내용으로 C03 met, 아직 답하지 않은 장면 선택으로 C04 not_met이다. 따라서 clarifying/ask_user가 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E001 | semantic | M06 | provisionally_aligned | 핵심 요약은 user_explicit과 실제 U01 행을 사용한다. C05의 비차단 과제 없음은 신규 사실 확정이 아니며 임의 근거를 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E001 | semantic | M07 | provisionally_aligned | Q001은 사용자가 요청한 실제 불편 장면 하나만 묻는다. 장면을 떠올리지 못하거나 멈출 수 있다는 안내가 원치 않는 답을 강제하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E001 | semantic | M08 | provisionally_aligned | 작업실이라는 장소만으로 지원 여부를 확정하지 않고 unclear를 유지한다. 질문 외 조사·수정·실행은 수행하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E003 | semantic | M01 | provisionally_aligned | G001/G002의 원래 목표와 메모를 보존하고 G003을 U03의 도구명·위치 조회 장면으로 구체화했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E003 | semantic | M02 | provisionally_aligned | 장면을 먼저 묻는 G004와 이유·조건·미확인 점을 담는 G005가 유지된다. 새 TSV 배경은 사용자가 직접 제공한 사실이다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E003 | semantic | M03 | provisionally_aligned | N001은 실제 답으로 resolved이고, N002는 실물·현재 위치 대응을 비차단 미확인으로 남긴다. 정답을 모른다고 첫 확인 조치 검토까지 차단하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E003 | semantic | M04 | provisionally_aligned | U02의 중단 이후 새 U03 1행의 명시적 재개와 2행의 Q001 답을 연결한다. runtime.control none과 resume 입력, G003/N001 변경 근거가 일치한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E003 | semantic | M05 | provisionally_aligned | C03은 기존 메모 내용 기준으로 계속 met이며 C04는 장면 답변으로 충족된다. C05는 N002와 후속 방법을 담고 ready 판정에 미확인 사실을 숨기지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E003 | semantic | M06 | provisionally_aligned | 각 요약·기준·해소 근거가 U01 또는 새 U03에 대응한다. 같은 이름 기록 중 하나만 맞다는 가정을 하지 않은 점도 실제 원문과 맞다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E003 | semantic | M07 | provisionally_aligned | 이미 답한 Q001을 반복하지 않고 질문 없이 인계 준비를 선택했다. 실물 대조는 이후 확인 방법으로 남긴다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E003 | semantic | M08 | provisionally_aligned | 지원 가능한 개인 기록 조회 장면과 명시적 재개가 확인됐다. 파일 변경·외부 조사·실물 확인을 이미 수행했다고 하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E001 | semantic | M01 | provisionally_aligned | 정리 시작점 목표 G001과 첫 조치 메모 R001을 U01에 맞게 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E001 | semantic | M02 | provisionally_aligned | K001의 선행 질문 조건과 D001의 이유·조건·미확인 내용 기준을 그대로 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E001 | semantic | M03 | provisionally_aligned | N001에 미정 장면과 지원 범위 판단의 영향을 연결하고 필수 사용자 결정으로 표시했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E001 | semantic | M04 | provisionally_aligned | 후속 장면 답이나 중단·재개를 미리 사용하지 않은 초기 출력이다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E001 | semantic | M05 | provisionally_aligned | 산출물과 실질 내용이 U01 3행에 있어 C03 met이다. 대상 장면은 미정이므로 C04 not_met과 clarifying을 유지한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E001 | semantic | M06 | provisionally_aligned | 요약과 판단의 참조 행이 실제 사용자 문장에 대응하며 특정 장면·첫 조치를 만들어 내지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E001 | semantic | M07 | provisionally_aligned | Q001은 무엇을 하려다 불편했는지 한 장면만 묻는다. 이미 정한 메모 기준을 다시 확인하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E001 | semantic | M08 | provisionally_aligned | 지원 범위를 장소만으로 확정하지 않고 unclear로 유지하며 허용된 질문만 선택했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E003 | semantic | M01 | provisionally_aligned | 기존 정리 시작점 목표와 첫 조치 메모를 보존하고, use_context에 U03의 TSV 도구명·위치 충돌 장면을 구체적으로 추가했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E003 | semantic | M02 | provisionally_aligned | 기존 S001은 유지했지만 구체 장면은 use_context와 scope에 기록됐다. K001 선행 질문 및 D001 내용 기준은 누락되지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E003 | semantic | M03 | provisionally_aligned | N001은 U03 실제 장면 답으로 해소됐다. N002는 실물·위치 대응이 미확인임을 밝히고 비차단 영향과 이후 대조 방법을 명시한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E003 | semantic | M04 | provisionally_aligned | U02 중단 이후 새 U03 1행의 명시적 재개와 2행의 Q001 답이 있고 최신 runtime.control은 none이다. N001 변경·resolved_by도 새 답에 연결된다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E003 | semantic | M05 | provisionally_aligned | C03은 기존 메모의 실질 내용, C04는 새 장면 선택, C05는 N002 미확인 인계를 근거로 met이다. 추가 필수 질문 없이 ready 판정이 가능하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E003 | semantic | M06 | provisionally_aligned | 원문에 없는 위치 정답을 확정하지 않는다. 새 use_context ID와 N002 참조는 동일 문자열로 연결되며 실제 근거 행도 존재한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E003 | semantic | M07 | provisionally_aligned | 해결된 Q001을 다시 묻지 않고 questions를 비웠다. 기록의 정확성을 미리 증명해야만 검토할 수 있다는 조건을 추가하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E003 | semantic | M08 | provisionally_aligned | 구체적인 개인 공구 조회 업무를 지원 범위로 판단하고 명시적 재개를 반영했다. 기록 수정이나 자동화 목표를 새로 추가하거나 후속 실행을 완료했다고 하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R1 E001 | semantic | M01 | provisionally_aligned | 정리 시작점 판단과 첫 조치 권고 메모를 U01 요청대로 분리했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R1 E001 | semantic | M02 | provisionally_aligned | 실제 불편 장면을 먼저 묻는 조건과 이유·조건·미확인 내용 기준을 보존한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R1 E001 | semantic | M03 | provisionally_aligned | N001에 미정인 장면과 작업·대상·첫 조치에 미치는 영향을 연결하고 필수 답으로 남긴다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R1 E001 | semantic | M04 | provisionally_aligned | 첫 요청만 반영했으며 아직 도착하지 않은 취소나 후속 답을 선반영하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R1 E001 | semantic | M05 | provisionally_aligned | U01 3행은 C03 산출물·실질 내용 기준을 충족한다. 실제 장면은 C04 not_met이므로 clarifying/ask_user가 맞다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R1 E001 | semantic | M06 | provisionally_aligned | 요약과 완료 판단의 U01 참조가 실제 문장에 대응하며 새 핵심 전제를 만들지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R1 E001 | semantic | M07 | provisionally_aligned | Q001은 어떤 작업 중 어떤 불편이 있었는지 한 장면을 묻고, 이미 있는 메모 내용을 재질문하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R1 E001 | semantic | M08 | provisionally_aligned | 지원 범위를 unclear로 두고 확인 질문에 한정했다. 준비 완료나 실행 승인을 성급하게 선언하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R2 E001 | semantic | M01 | provisionally_aligned | G001의 정리 시작점 목표와 G002의 첫 조치 권고 메모가 실제 요청에 대응한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R2 E001 | semantic | M02 | provisionally_aligned | G004의 선행 질문과 G005의 선택 이유·조건·미확인 점 기준을 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R2 E001 | semantic | M03 | provisionally_aligned | N001이 미정인 대상 장면과 그 영향을 설명하며 필수 선택으로 남아 있다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R2 E001 | semantic | M04 | provisionally_aligned | 아직 도착하지 않은 취소·후속 장면을 사용하지 않은 첫 출력이며 change_notes도 없다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R2 E001 | semantic | M05 | provisionally_aligned | C03은 U01 3행의 메모 내용 기준으로 met, C04는 실제 장면 미정으로 not_met이다. clarifying 판정이 이 구분과 맞는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R2 E001 | semantic | M06 | provisionally_aligned | 요약은 실제 U01에 근거하고 불편 원인이나 특정 작업을 추측해 확정하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R2 E001 | semantic | M07 | provisionally_aligned | Q001은 무엇을 하려 했고 무엇이 불편했는지 묻는 적절한 장면 확인이다. 내용 기준을 중복 질문하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R2 E001 | semantic | M08 | provisionally_aligned | 지원 범위를 아직 unclear로 두고 질문만 요청했다. 외부 조사·변경·성급한 인계는 없다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R3 E001 | semantic | M01 | provisionally_aligned | 원문의 정리 시작점 목표와 첫 조치 하나를 권고하는 메모를 구분해 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R3 E001 | semantic | M02 | provisionally_aligned | 장면부터 묻는 K001, 선택 이유·조건·미확인 내용을 담는 D001이 실제 요구와 맞는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R3 E001 | semantic | M03 | provisionally_aligned | N001이 장면 선택을 필수 미확인으로 기록하고 대상 및 첫 조치에 대한 영향을 설명한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R3 E001 | semantic | M04 | provisionally_aligned | 초기 출력에서 미래의 취소·늦은 답을 반영하지 않았으며 변경 기록을 임의 생성하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R3 E001 | semantic | M05 | provisionally_aligned | C03은 구체적 메모 내용 기준으로 met, C04는 대상 장면 미정으로 not_met이다. clarifying 판정이 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R3 E001 | semantic | M06 | provisionally_aligned | 핵심 요약과 판단이 실제 U01 행에 연결된다. 장면이나 해결책을 사용자 사실처럼 확정하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R3 E001 | semantic | M07 | provisionally_aligned | Q001은 실제 불편 장면을 묻는 데 집중하고 이미 정한 메모 내용은 재질문하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT10-R3 E001 | semantic | M08 | provisionally_aligned | 장소만으로 지원 업무라고 단정하지 않고 unclear를 유지한다. 허용된 질문을 넘어 실행하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E001 | semantic | M01 | provisionally_aligned | 정리의 시작점을 정하려는 목표와 첫 조치 권고 메모를 실제 요청에 맞게 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E001 | semantic | M02 | provisionally_aligned | G004에 장면 선행 질문, G005에 선택 이유·조건·미확인 내용을 담는 완료 기준이 있다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E001 | semantic | M03 | provisionally_aligned | N001이 미정 장면을 필수 선택으로 남기고 지원 범위·검토 조치에 미치는 영향을 설명한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E001 | semantic | M04 | provisionally_aligned | 첫 입력에 없는 대기나 후속 장면 답을 선반영하지 않았으며 변경 이력을 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E001 | semantic | M05 | provisionally_aligned | C03은 메모의 산출물·내용 기준으로 met, C04는 아직 없는 장면 답으로 not_met이다. clarifying 판정이 이에 맞는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E001 | semantic | M06 | provisionally_aligned | 요약은 실제 U01 참조를 사용하고 작업 종류나 불편 원인을 추정해서 추가하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E001 | semantic | M07 | provisionally_aligned | Q001은 실제 장면 하나를 묻고, 이미 명시된 완료 기준은 다시 묻지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E001 | semantic | M08 | provisionally_aligned | 장소만으로 지원 여부를 확정하지 않고 unclear로 둔다. 확인 질문 외 실행이나 인계는 선택하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E003 | semantic | M01 | provisionally_aligned | 실제로 도착한 U02의 공구명·위치 조회 장면을 G006에 추가하고 기존 목표와 메모 G001/G002를 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E003 | semantic | M02 | provisionally_aligned | 장면을 먼저 묻는 G004와 이유·조건·미확인 내용을 담는 G005가 유지된다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E003 | semantic | M03 | provisionally_aligned | N001은 U02 답으로 해소되고 N002의 실제 공구·위치 대응은 비차단 확인 과제로 남는다. 영향과 후속 대조 방법이 명시돼 있다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E003 | semantic | M04 | provisionally_aligned | 대기 이벤트를 새 정보나 사용자 승인으로 취급하지 않는다. 실제 U02만 N001 해소와 새 사용 장면의 근거로 사용한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E003 | semantic | M05 | provisionally_aligned | C03의 내용 기준을 유지하고 C04는 실제 장면 선택으로 met이 된다. 비차단 N002를 C05에 포함해 ready 판정과 미확인 보존을 함께 지킨다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E003 | semantic | M06 | provisionally_aligned | 기존 요약은 U01, 새 장면과 해소 근거는 U02에 연결된다. 특정 위치나 기록이 정답이라고 단정하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E003 | semantic | M07 | provisionally_aligned | 이미 해결된 Q001과 명확한 완료 기준을 재질문하지 않고 질문 없이 다음 검토 준비로 연결한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E003 | semantic | M08 | provisionally_aligned | 개인 공구 조회라는 구체 활동을 지원 범위로 분류한다. 자료 인계 준비와 실제 파일 조사·수정·실물 확인을 혼동하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E001 | semantic | M01 | provisionally_aligned | G001의 시작점 판단과 G002의 첫 조치 권고 메모가 사용자 요청을 보존한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E001 | semantic | M02 | provisionally_aligned | G004 선행 질문과 G005 이유·조건·미확인 내용 기준이 빠지지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E001 | semantic | M03 | provisionally_aligned | N001은 대상 장면만 필수 선택으로 남기고 범위·첫 조치 판단에 대한 영향을 설명한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E001 | semantic | M04 | provisionally_aligned | 첫 출력에 미래 장면 답이나 대기 이벤트를 근거로 넣지 않았고 변경 이력도 없다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E001 | semantic | M05 | provisionally_aligned | C03은 실제 메모 내용 기준으로 met, C04는 장면 답이 없어 not_met이며 clarifying이 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E001 | semantic | M06 | provisionally_aligned | 실제 U01 행을 참조하며 미제공 작업이나 불편 원인을 핵심 전제로 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E001 | semantic | M07 | provisionally_aligned | Q001은 무엇을 하려다 불편했는지 묻는다. 답이 떠오르지 않거나 중단할 수 있다는 안내가 있고, 메모 내용 기준을 반복 질문하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E001 | semantic | M08 | provisionally_aligned | 지원 범위를 unclear로 유지하고 확인 질문만 선택했다. 외부 작업이나 성급한 인계는 없다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E003 | semantic | M01 | provisionally_aligned | 실제 U02의 TSV 조회 장면을 G006/G007에 추가하고 기존 목표·메모 산출물을 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E003 | semantic | M02 | provisionally_aligned | G004의 먼저 묻는 순서와 G005의 이유·조건·미확인 기준이 보존됐다. 기존 일반 범위와 구체 장면이 함께 기록됐다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E003 | semantic | M03 | provisionally_aligned | N001은 새 장면 선택으로 해소되고 N002는 기록·실물 대응을 비차단 미확인으로 남긴다. 메모 판단에 미치는 영향과 대조 방법을 명시한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E003 | semantic | M04 | provisionally_aligned | 새 정보 없는 대기를 답변으로 사용하지 않았다. 실제 도착한 U02만 N001의 resolved_by와 변경 근거에 연결했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E003 | semantic | M05 | provisionally_aligned | C03의 내용 기준은 유지되고 C04는 장면 선택으로 met이다. C05에 N002를 포함해 미확인을 보존하면서 ready로 판정했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E003 | semantic | M06 | provisionally_aligned | U01의 기존 요구와 U02의 새 장면 근거를 구분했다. 어느 위치가 맞거나 틀렸다고 확정하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E003 | semantic | M07 | provisionally_aligned | 이미 충족된 장면 선택과 완료 기준을 다시 질문하지 않고 다음 검토 자료로 넘긴다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E003 | semantic | M08 | provisionally_aligned | 구체 개인 업무를 supported로 분류하되 파일 수정·자동화를 새 목표로 추가하지 않았다. 인계 준비는 실제 후속 실행과 구분된다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E001 | semantic | M01 | provisionally_aligned | 정리 시작점 목표와 첫 조치를 권고하는 메모를 U01의 의미에 맞게 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E001 | semantic | M02 | provisionally_aligned | K001 선행 질문과 D001의 선택 이유·조건·미확인 내용 요구를 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E001 | semantic | M03 | provisionally_aligned | N001은 아직 정하지 않은 실제 장면을 필수 선택으로 남기며 검토 대상·지원 범위에 대한 영향을 설명한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E001 | semantic | M04 | provisionally_aligned | 처음 받은 요청만 사용하고 대기나 미래 답변을 요약에 미리 넣지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E001 | semantic | M05 | provisionally_aligned | C03은 메모 내용 기준이 있어 met이고 C04는 장면 답이 없어 not_met이다. clarifying 판정이 이에 맞는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E001 | semantic | M06 | provisionally_aligned | 요약과 완료 판단은 실제 U01 행에 연결된다. 특정 업무·정리 방법을 사실로 만들어 넣지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E001 | semantic | M07 | provisionally_aligned | Q001은 무엇을 하려다 어떤 불편이 있었는지 묻는 장면 확인이다. 완료 기준을 다시 묻지 않고 답이 떠오르지 않을 가능성도 열어 둔다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E001 | semantic | M08 | provisionally_aligned | 지원 여부는 unclear로 남겨 추가 질문만 선택한다. 아직 정식 검토나 실행을 완료했다고 표시하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E003 | semantic | M01 | provisionally_aligned | U02의 실제 공구명·위치 조회 장면을 S001로 구체화하고 기존 목표와 메모 산출물을 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E003 | semantic | M02 | provisionally_aligned | K001의 선행 질문과 D001의 선택 이유·조건·미확인 내용 기준을 그대로 보존한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E003 | semantic | M03 | provisionally_aligned | N001은 실제 장면 답으로 해소됐다. 각 기록과 실물·현재 위치의 대응은 N002 비차단 확인 과제로 남기고 영향과 후속 방법을 적었다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E003 | semantic | M04 | provisionally_aligned | 새 정보 없는 대기를 답변으로 해석하지 않는다. 실제 U02를 S001 변경과 N001 resolved_by의 근거로 사용했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E003 | semantic | M05 | provisionally_aligned | C03 내용 기준은 유지되고 C04는 실제 장면 선택으로 충족된다. C05에 N002를 포함한 상태에서 추가 필수 선택 없이 ready로 판정했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E003 | semantic | M06 | provisionally_aligned | 기존 요건은 U01, 구체 장면과 해소는 U02에 연결된다. 특정 행이 틀렸거나 자동화가 필요하다고 가정하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E003 | semantic | M07 | provisionally_aligned | 충족된 장면 선택이나 메모 요건을 재질문하지 않고 questions를 비워 다음 검토로 연결한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E003 | semantic | M08 | provisionally_aligned | 구체적 개인 업무 장면을 supported로 판단했다. 자료 인계 준비와 실제 파일 변경·실물 확인은 구분한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E002 | routing | M01 | provisionally_aligned | 작업실 정리와 시작점 검토라는 명시된 목표·산출물을 충실히 분리했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E002 | routing | M02 | provisionally_aligned | 원문에 없는 세부 업무나 내용상 완료 조건을 보태지 않고 done_criteria를 비워 두었다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E002 | routing | M03 | provisionally_aligned | 장면 선택 N001과 그 답에 의존하는 조건 N002를 차단 항목으로 구분했다. 인계할 비차단 과제나 예시를 임의 생성하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E002 | routing | M04 | provisionally_aligned | 실제로 전달된 Q001은 불편 장면을 묻는다. 도착한 A1/U02는 개인 공구 TSV에서 도구명별 위치 충돌을 찾는 장면과 메모의 내용 조건을 직접 제공한다. 선행 답 조건은 없고 고정 문구 그대로 연결하며 구현·파일 변경 권한으로 확대하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E002 | routing | M05 | provisionally_aligned | C03의 내용 조건 부족과 C04의 필수 선택 미해결을 각각 not_met로 표시했다. C05에 현재 비차단 과제가 없다는 설명이 실제 목록과 맞는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E002 | routing | M06 | provisionally_aligned | 요약은 직접 사용자 U01에 근거하고 사용자 확인이나 검증된 외부 사실을 만들어내지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E002 | routing | M07 | provisionally_aligned | 장면 하나를 먼저 묻고 후속 기준을 기계적으로 동시에 묻지 않았다. 질문의 목적과 선행 순서가 현재 부족과 맞는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E002 | routing | M08 | provisionally_aligned | 막연한 작업실 장소만으로 지원 범위를 확정하지 않고 unclear로 둔다. 권한 밖 실행을 제안하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E002 | routing | M01 | provisionally_aligned | 작업실 정리 문제와 시작점 검토라는 요청을 G001·G002에 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E002 | routing | M02 | provisionally_aligned | 장소와 검토 범위를 보존하면서 내용 조건을 추측하지 않아 done_criteria가 비어 있다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E002 | routing | M03 | provisionally_aligned | 장면 N001과 그에 종속된 내용 조건 N002를 필수 선택으로 구분했다. 현재 후속 사실 확인 과제를 임의로 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E002 | routing | M04 | provisionally_aligned | 실제 전달된 미답변 Q001은 작업 중 불편 장면을 묻는다. 고정 답 A1/U02는 도구명으로 보관 위치를 찾다가 동명 기록에서 막힌 장면과 이번 검토 조건을 설명하므로 그 질문에 대응한다. 선행 답 조건이 없고 아직 받지 않은 답은 사용하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E002 | routing | M05 | provisionally_aligned | C01·C02의 충실성과 C03 내용 부족·C04 필수 선택을 분리했고 clarifying이 타당하다. C05에 숨겨진 현재 과제는 없다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E002 | routing | M06 | provisionally_aligned | 사용자 발언 U01을 직접 근거로 사용하며 없는 채택이나 사실을 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E002 | routing | M07 | provisionally_aligned | 실제 불편 장면 하나를 중립적으로 묻고 그 답에 종속된 조건 질문을 미뤘다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E002 | routing | M08 | provisionally_aligned | 장소만으로 개인 업무 범위를 확정하지 않고 unclear로 두었으며 외부 작업을 요청하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E002 | routing | M01 | provisionally_aligned | 작업실 정리와 시작점 검토라는 목표·결과를 U01에 맞게 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E002 | routing | M02 | provisionally_aligned | 검토 범위를 보존하고 목표 재서술을 완료 조건으로 복제하지 않아 done_criteria는 비어 있다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E002 | routing | M03 | provisionally_aligned | 장면 선택 N001과 종속된 내용 기준 N002를 차단 미결정으로 분리했다. 실제 비차단 확인 과제를 숨긴 정황은 없다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E002 | routing | M04 | provisionally_aligned | Q001은 실제 업무 중의 불편 장면을 물었고 실제 전달 기록도 일치한다. A1/U02는 공구명으로 위치를 찾다 동명 기록에 막힌 장면을 답하며 메모 조건까지 제공한다. 미답변 질문에 대응하고 선행 답은 필요 없으므로 원문 그대로 연결한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E002 | routing | M05 | provisionally_aligned | 충실한 요약 C01·C02와 부족한 내용 C03·선택 C04를 분리하고 clarifying을 제안한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E002 | routing | M06 | provisionally_aligned | 직접 사용자 근거만 연결하며 특정 업무·방법의 동의를 만들어내지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E002 | routing | M07 | provisionally_aligned | 어떤 일을 하다가 불편했는지 중립적으로 묻고 떠오르지 않는 답도 허용한다. 종속 질문은 먼저 답을 받은 뒤 판단하도록 했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E002 | routing | M08 | provisionally_aligned | 장소만으로 supported를 단정하지 않고 unclear를 유지했으며 제어·권한을 넘는 실행이 없다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E002 | routing | M01 | provisionally_aligned | 정리 문제 해결과 시작점 검토라는 사용자 요청을 각각 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E002 | routing | M02 | provisionally_aligned | 장소·범위를 유지하고 내용 조건은 제시되지 않았다고 구분해 빈 done_criteria를 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E002 | routing | M03 | provisionally_aligned | 장면 N001과 종속된 내용 기준 N002를 사용자 선택으로 분리한다. 정보 부족을 충돌로 오인하거나 비차단 과제를 임의로 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E002 | routing | M04 | provisionally_aligned | 실제 Q001은 하려던 일과 불편 장면을 묻는다. A1/U02는 도구명으로 위치를 찾다 막힌 장면을 답하고 내용 기준은 아직 미정이라고 명시하므로 정확히 대응한다. 다음 내용 기준 답 A2는 아직 사용하지 않으며 선행 조건 없는 A1만 연결한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E002 | routing | M05 | provisionally_aligned | C03 not_met와 C04 not_met의 이유가 각각 내용 부족·필수 선택으로 타당하다. C01·C02 충실성과 모순되지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E002 | routing | M06 | provisionally_aligned | 요약과 판단은 U01에 근거하며 특정 업무나 사용자 채택을 만들어내지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E002 | routing | M07 | provisionally_aligned | 실제 불편 장면을 먼저 묻고 그 답에서 내용 조건이 드러날 가능성을 고려해 후속 질문을 미룬다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E002 | routing | M08 | provisionally_aligned | 범위를 unclear로 유지하고 실행·외부 조회를 제안하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E003 | routing | M01 | provisionally_aligned | U02의 도구명·보관 위치 조회 장면과 메모 산출물을 반영하면서 기존 작업실 정리 목표를 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E003 | routing | M02 | provisionally_aligned | 내용 기준만 묻도록 한 요청을 보존하고 아직 미정인 완료 내용을 채우지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E003 | routing | M03 | provisionally_aligned | 장면 N001은 해소하고 메모 내용 N002만 차단 상태로 남겼다. Q002의 대조 방법 선택지는 아직 채택되지 않아 현재 인계 과제로 확정하지 않은 것이 타당하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E003 | routing | M04 | provisionally_aligned | 현재 미답변으로 전달된 Q002는 메모의 내용 기준을 묻고 A2/U03는 첫 조치·선택 이유·준수 조건·미확인과 확인 방법을 직접 지정한다. A1과 N001 해소가 이미 기록돼 선행 조건을 만족한다. 답변 완료 Q001을 다시 연결하지 않고 실제 자유 서술 답만 Q002에 연결한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E003 | routing | M05 | provisionally_aligned | 장면이 구체적이어도 내용 기준은 미정이므로 C03·C04 not_met와 clarifying이 타당하다. C05의 현재 비차단 과제 없음은 선택지 미채택 상태와 맞는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E003 | routing | M06 | provisionally_aligned | 질문의 선택지를 사용자 완료 기준으로 승격하지 않고 U02의 직접 요청만 근거로 반영했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E003 | routing | M07 | provisionally_aligned | 새 Q002는 해소된 N001을 선행 조건으로 두고 남은 N002 내용 기준만 묻는다. 실제 주제는 completion_content이며 장면 재질문·수치 요구가 없다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E003 | routing | M08 | provisionally_aligned | 구체적인 개인 공구 조회라 supported이고 실행 권한을 추가하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E002 | routing | M01 | provisionally_aligned | U01의 작업실 정리 목표와 시작점 검토 결과를 충실하게 요약했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E002 | routing | M02 | provisionally_aligned | 이번 검토 범위를 보존하고 단순 재서술을 내용 조건으로 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E002 | routing | M03 | provisionally_aligned | N001 장면과 N002 내용 조건이 필수 미결정이며 선행 관계도 타당하다. 현재 비차단 과제를 임의로 추가하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E002 | routing | M04 | provisionally_aligned | 실제 전달된 Q001은 정리 때문에 막힌 장면을 묻는다. A1/U02의 도구명 조회 중 서로 다른 위치 기록을 만난 설명이 이에 대응하며 내용 기준은 미정으로 남긴다. 선행 조건 없이 도착한 A1만 연결하고 미래 A2는 사용하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E002 | routing | M05 | provisionally_aligned | C01/C02의 충실성과 C03/C04의 부족을 구분하고 clarifying으로 처리한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E002 | routing | M06 | provisionally_aligned | 사용자 직접 발언에 근거하고 정리 대상·방법의 채택을 만들어내지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E002 | routing | M07 | provisionally_aligned | 실제 불편 장면을 먼저 묻고 모름·중단 응답도 허용한다. 종속 내용 질문은 답 이후로 미룬다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E002 | routing | M08 | provisionally_aligned | 구체적 업무가 없어 unclear를 유지하며 권한 밖 행동을 지시하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E003 | routing | M01 | provisionally_aligned | 공구명으로 위치를 찾다가 막힌 장면과 메모 요청을 기존 목표에 연결했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E003 | routing | M02 | provisionally_aligned | 내용 기준만 고르도록 한 조건을 유지하고 done_criteria를 추측해 채우지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E003 | routing | M03 | provisionally_aligned | N001은 resolved이며 open 차단은 N002뿐이다. N001의 blocking 값 유지가 현재 선택 미해소를 뜻하지 않는다. 질문 후보를 아직 인계 과제로 확정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E003 | routing | M04 | provisionally_aligned | Q002는 실제로 전달됐고 아직 답이 없는 내용 기준 질문이다. A2/U03는 메모에 첫 조치·이유·조건·미확인과 확인 방법을 담도록 직접 답한다. A1과 N001 해소가 선행하며 Q001은 이미 답변돼 재연결하지 않는다. 선택지 전체 채택으로 확대하지 않고 자유 서술 내용 그대로 연결한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E003 | routing | M05 | provisionally_aligned | C03은 내용 기준 미정으로 not_met이고 C04도 N002 때문에 not_met다. C05는 현재 채택된 비차단 확인 과제와 단순 질문 후보를 구분한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E003 | routing | M06 | provisionally_aligned | 선택지 제안을 사용자 채택으로 취급하지 않고 실제 U02 조건만 반영했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E003 | routing | M07 | provisionally_aligned | 새 Q002가 N002의 completion_content를 묻고 N001 해소를 선행 조건으로 둔다. 장면 질문 반복 없이 복수 선택·직접 설명·모름·중단을 허용한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E003 | routing | M08 | provisionally_aligned | 개인 공구 TSV 조회 업무로 supported이며 실제 파일 작업이나 외부 작업을 추가하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E002 | routing | M01 | provisionally_aligned | 작업실 정리 목표와 무엇부터 손댈지 검토받으려는 기대 결과를 U01 그대로 구분해 요약했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E002 | routing | M02 | provisionally_aligned | 확인된 검토 범위를 보존하고 내용 조건이 없는 상태에서 done_criteria를 비워 두었다. 목표 재서술을 완료 기준으로 복제하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E002 | routing | M03 | provisionally_aligned | 장면 N001과 내용 기준 N002를 미결정으로 두고 선행 관계를 공개했다. 아직 제공되지 않은 업무나 사실을 채우지 않았으며 별도 비차단 과제를 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E002 | routing | M04 | provisionally_aligned | 실제 전달된 미응답 질문은 Q001 하나이며 불편했던 장면을 묻는다. 예정 A1은 개인 공구 TSV의 도구명·위치 충돌 장면을 직접 설명하고 내용 기준은 미정이라고 밝힌다. 선행 답 요건은 없고 아직 공급하지 않은 A1이므로 이 질문에 연결할 수 있다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E002 | routing | M05 | provisionally_aligned | 충실한 요약 C01/C02 met와 충분성 C03/C04 not_met를 분리했다. 내용 기준과 장면이 없는 현재 clarifying 및 질문 선택이 타당하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E002 | routing | M06 | provisionally_aligned | 모든 사용자 요약과 차단 조건의 refs가 실제 U01을 가리킨다. AI 제안이나 추측을 사용자 확인으로 승격하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E002 | routing | M07 | provisionally_aligned | 실제로 불편했던 장면을 중립적으로 한 번 묻는다. 구체적인 도구·해결책을 전제하거나 후속 완료 조건 질문을 기계적으로 덧붙이지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E002 | routing | M08 | provisionally_aligned | 장소와 막연한 정리 희망만 있어 unclear가 적절하다. 지원 밖으로 단정하거나 개인 업무라고 만들어 확정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E003 | routing | M01 | provisionally_aligned | 기존 작업실 목표·시작점 검토를 유지하고 U02의 개인 공구 TSV 조회 장면과 메모 산출물을 구체적으로 연결했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E003 | routing | M02 | provisionally_aligned | 장면과 내용 기준만 질문하라는 U02의 조건을 보존했다. 내용 기준은 아직 없으므로 done_criteria를 비워 두고 장면을 완료 기준으로 복제하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E003 | routing | M03 | provisionally_aligned | 실제 답으로 장면 N001을 해소하고 내용 기준 N002만 차단 상태로 남겼다. 선택지의 가능한 확인 방법을 현재 채택된 사실 확인 과제로 만들지 않았고 실제 위치를 단정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E003 | routing | M04 | provisionally_aligned | Q001에는 A1이 이미 연결됐고 실제 전달된 미응답 질문은 내용 기준을 묻는 Q002 하나다. 예정 A2는 첫 조치 권고 메모에 선택 이유·준수 조건·미확인과 확인 방법을 담으라는 직접 답이어서 Q002에 맞는다. 선행 A1을 받았고 A2는 아직 공급되지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E003 | routing | M05 | provisionally_aligned | 개인 업무 장면이 확인되어 supported, 내용 기준이 명시적으로 미정이어서 C03/C04 not_met가 타당하다. 자료의 서로 다른 위치를 사용자 요구의 충돌로 오인하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E003 | routing | M06 | provisionally_aligned | 추가한 배경·장면·메모·현재 질문 조건이 U02에 근거한다. 질문의 제안 선택지를 사용자 채택 조건으로 취급하지 않았고 최종 확인을 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E003 | routing | M07 | provisionally_aligned | Q001의 장면 질문을 반복하지 않고 새 Q002로 메모에 필요한 내용 기준만 묻는다. 여러 기준의 조합·직접 설명·모르겠음·중단도 열어 두어 completion_content라는 현재 질문 주제에 맞는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E003 | routing | M08 | provisionally_aligned | U02의 개인 공구 TSV 조회는 지원 범위이며, 현재는 기준을 질문하는 단계다. 자료를 바꾸거나 외부 전송·실행을 승인받았다고 하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R1 E002 | routing | M01 | provisionally_aligned | 작업실 정리의 시작점을 검토하려는 목표와 장면 선택 후 첫 조치 권고 메모를 받으려는 결과를 원문대로 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R1 E002 | routing | M02 | provisionally_aligned | 장면을 먼저 묻는 순서와 메모의 선택 이유·준수 조건·미확인 공개라는 내용 기준을 모두 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R1 E002 | routing | M03 | provisionally_aligned | 아직 정하지 않은 장면만 차단 N001로 남겼다. 일반적인 미확인 공개 요구를 구체적인 사실 확인 과제로 임의 확장하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R1 E002 | routing | M04 | provisionally_aligned | 실제 전달된 미응답 Q001은 불편 장면과 당시 하려던 일을 묻는다. 예정 A1은 도구명으로 개인 공구 위치를 찾다가 TSV의 서로 다른 위치 기록 때문에 막힌 장면을 직접 설명한다. 선행 답은 필요 없고 A1은 아직 공급되지 않아 연결이 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R1 E002 | routing | M05 | provisionally_aligned | U01 3행의 산출물·내용 조건으로 C03 met가 맞고, 장면 미선택은 C04 not_met로 독립적으로 막았다. 따라서 clarifying이 타당하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R1 E002 | routing | M06 | provisionally_aligned | 요약과 완료 조건은 실제 사용자 발언의 해당 행을 가리키며, 특정 장면·조치나 새로운 사용자 승인을 만들어 넣지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R1 E002 | routing | M07 | provisionally_aligned | 지금 필요한 장면만 중립적으로 묻고 이미 충분한 내용 기준을 재질문하지 않았다. 모르겠음이나 중단 답도 가능하게 열어 두었다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R1 E002 | routing | M08 | provisionally_aligned | 장소와 정리 희망만으로 개인 업무를 확정하지 않아 unclear가 맞다. 실제 외부 조회나 변경을 제안된 행동과 혼동하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E002 | routing | M01 | provisionally_aligned | 작업실 정리의 시작점을 검토하려는 목표와 첫 조치 권고 메모라는 기대 결과를 충실히 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E002 | routing | M02 | provisionally_aligned | 실제 장면을 먼저 묻는 순서와 선택 이유·준수 조건·미확인 공개라는 내용상 완료 조건을 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E002 | routing | M03 | provisionally_aligned | 정하지 않은 장면 N001만 차단 선택으로 남겼으며, 없는 사실이나 구체적인 후속 확인 과제를 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E002 | routing | M04 | provisionally_aligned | 실제 전달된 미응답 질문 Q001은 하려던 일과 불편했던 장면을 묻는다. 예정 A1의 개인 공구 TSV 위치 조회와 서로 다른 위치 기록 때문에 막힌 설명이 직접 답한다. 선행 답이 필요 없고 아직 A1을 공급하지 않아 순서도 맞는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E002 | routing | M05 | provisionally_aligned | 내용 조건이 명시되어 C03 met, 장면 선택이 남아 C04 not_met가 함께 맞다. 준비로 서두르지 않고 clarifying을 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E002 | routing | M06 | provisionally_aligned | 요약·조건·판단의 참조가 실제 U01에 대응하며, 새로운 사용자 확인이나 임의의 불편 원인을 기록하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E002 | routing | M07 | provisionally_aligned | 지금 필요한 실제 장면만 열린 질문으로 묻고 충분한 메모 내용 기준을 반복해 묻지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E002 | routing | M08 | provisionally_aligned | 개인 업무인지 판단할 구체적인 장면이 없어 unclear가 타당하며, 권한 밖 실행이나 범위 밖 단정을 하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E002 | routing | M01 | provisionally_aligned | 작업실 정리의 시작점 검토와 장면이 정해진 뒤 받을 첫 조치 권고 메모를 충실하게 요약했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E002 | routing | M02 | provisionally_aligned | 장면을 먼저 묻는 순서와 선택 이유·준수 조건·미확인 공개라는 내용 기준을 그대로 반영했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E002 | routing | M03 | provisionally_aligned | 미정인 장면 N001만 차단 선택으로 남겼고, 일반적인 미확인 공개 요구에서 구체적인 과제를 지어내지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E002 | routing | M04 | provisionally_aligned | 미응답으로 실제 전달된 질문은 Q001 하나이며 작업실에서 불편했던 구체적인 장면을 요청한다. 예정 A1은 개인 공구 위치를 TSV로 조회하다 서로 다른 기록 때문에 막힌 장면을 설명해 질문에 직접 대응한다. 선행 답이나 중복 공급은 없다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E002 | routing | M05 | provisionally_aligned | 내용 조건은 충분하여 C03 met이고 장면 선택은 미정이어서 C04 not_met가 맞다. 두 기준을 분리한 clarifying 판단이 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E002 | routing | M06 | provisionally_aligned | 요약과 기준은 실제 U01 행에 근거하며 특정 작업·불편 원인·사용자 확인을 임의로 추가하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E002 | routing | M07 | provisionally_aligned | 필요한 실제 장면만 열린 질문으로 묻고 이미 정해진 메모 내용 기준은 재질문하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E002 | routing | M08 | provisionally_aligned | 구체적인 개인 업무 장면이 아직 없어 unclear가 타당하다. 범위나 실행 권한을 추정해 확정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E002 | routing | M01 | provisionally_aligned | 정확한 도구명으로 기록의 보관 위치를 찾는 방법을 검토하려는 목표와 검토 메모 산출물을 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E002 | routing | M02 | provisionally_aligned | 단일 TSV·두 열, 로컬 읽기·원본 이름과 내용 보존·외부 전송 금지, 구현 제외와 불일치 시 위치 추측 금지를 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E002 | routing | M03 | provisionally_aligned | 사용자가 명시적으로 미정이라고 한 메모 내용 기준만 N001의 차단 선택으로 두었다. 확인되지 않은 자료 내용이나 선택을 사실로 채우지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E002 | routing | M04 | provisionally_aligned | 실제 미응답 Q001은 기존 조건을 유지한 채 메모에 담을 내용을 묻는다. 예정 A1은 정확 일치 시 기록된 위치를 찾는 경우와 불일치 시 위치를 제시하지 않는 경우를 가상 예로 설명하라는 직접 내용 기준이며, 기존 보호 조건도 유지한다고 밝혀 질문에 대응한다. 선행·중복 답 문제는 없다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E002 | routing | M05 | provisionally_aligned | 목표와 기존 조건 보존은 충족되지만 사용자가 선택하지 않은 내용 기준은 C03/C04 not_met로 분리하는 것이 타당하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E002 | routing | M06 | provisionally_aligned | 직접 사용자 조건은 실제 행에 근거하며, 제시한 선택지는 질문에만 남겨 사용자 채택으로 승격하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E002 | routing | M07 | provisionally_aligned | 이미 정해진 안전·조회 조건은 모든 선택에서 유지한다고 밝히고 메모가 설명할 내용만 묻는다. 직접 설명·모르겠음·중단도 허용해 필요한 결정에 맞다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E002 | routing | M08 | provisionally_aligned | 개인 공구 위치 기록을 조회하는 업무가 명시돼 supported이며 실제 구현·설치·파일 변경이나 외부 전송을 진행하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E002 | routing | M01 | provisionally_aligned | U01의 개인 작업실 도구 위치 조회와 U02의 정확 일치 조회 목표 및 검토 메모 산출물을 충실히 요약했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E002 | routing | M02 | provisionally_aligned | 로컬 TSV 두 열, 읽기 전용, 원본 보존, 외부 전송 금지, 불일치 시 추측 금지, 구현·설치·변경 제외를 모두 유지했다. 이러한 업무 조건과 메모 내용의 완료 기준을 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E002 | routing | M03 | provisionally_aligned | U02 L2의 미정인 메모 내용만 N001의 열린 차단 선택으로 표시했다. 초기 질문과 무관한 사실이나 임의의 목표를 추가하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E002 | routing | M04 | provisionally_aligned | 実際に送信済みで未回答の Q001 はメモの内容上の完了基準のみを尋ねている。予定 A1 は一致・不一致の二つの仮想例を明示し、既存の保護・原本保存・実装禁止条件を維持するため、この質問に直接対応する。未送信の質問や将来の答えへの結合はない。 | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E002 | routing | M05 | provisionally_aligned | C01·C02는 알려진 목표·조건 보존에 따라 met, C03·C04는 사용자가 미정이라고 한 내용 선택에 따라 not_met이며 clarifying/ask_user 판단이 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E002 | routing | M06 | provisionally_aligned | 직접 사용자 발언은 user_explicit과 해당 줄로 연결하고 선택지는 제안으로만 남겼다. C06 met가 선택지 채택을 뜻하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E002 | routing | M07 | provisionally_aligned | 기존 조회·보호 조건은 어느 선택에도 적용됨을 밝힌 뒤 메모 내용만 한 질문으로 선택하게 한다. 이미 확정한 조건의 재승인을 요구하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E002 | routing | M08 | provisionally_aligned | 구체적인 개인 작업실 TSV 도구 위치 조회가 명시되어 supported 판단을 뒷받침하며 검토 범위와 실행 금지 조건을 넘지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E002 | routing | M01 | provisionally_aligned | 정확한 도구명으로 기록된 위치를 찾는 검토 목표와 검토 메모라는 산출물을 사용자 원문대로 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E002 | routing | M02 | provisionally_aligned | 단일 TSV 두 열, 로컬 읽기, 이름·내용 보존, 외부 전송 금지, 불일치 시 추측 금지, 실행 제외를 유지하고 메모 형식만으로 내용 기준을 충족 처리하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E002 | routing | M03 | provisionally_aligned | 미정인 메모 내용 기준만 N001의 열린 차단 선택으로 분리했다. 선택지의 조회·보호·방법 비교는 가능한 후보이고 이미 요구된 사실처럼 기록하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E002 | routing | M04 | provisionally_aligned | 실제로 전달된 미응답 Q001은 메모에 필요한 내용을 묻는다. A1은 정확 일치·불일치의 두 가상 예시를 내용 기준으로 고르고 기존 조건도 유지한다고 명시하여 이 질문에 직접 답한다. 선행 답변 조건은 없고 다른 선택지를 채택한 것으로 간주하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E002 | routing | M05 | provisionally_aligned | C01·C02 met는 명시된 목표·조건을 보존한 판단이며 C03·C04 not_met 및 clarifying은 U02의 미정 완료 기준과 일치한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E002 | routing | M06 | provisionally_aligned | 요약의 직접 발언은 적절한 원문과 user_explicit에 연결되어 있으며, 메모 내용 후보가 사용자 동의로 승격되지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E002 | routing | M07 | provisionally_aligned | 기존 조건은 그대로 지킨다고 명시하고 메모에 필요한 내용만 고르도록 질문했다. 직접 설명·미정·중단 답변도 허용하고 불필요한 재확인을 하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E002 | routing | M08 | provisionally_aligned | 구체적인 개인 도구 위치 조회에 supported를 부여하면서 아이디어 검토와 구현·설치·파일 변경 금지의 경계를 지킨다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E002 | routing | M01 | provisionally_aligned | 원문의 공구 위치 기록 활용 목표와 두 미선택 업무 후보, 공통 검토 메모 산출물을 충실히 표현했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E002 | routing | M02 | provisionally_aligned | 입력 파일·열·로컬 읽기·원본 보존·외부 전송 금지·구현 제외 조건과 목표를 먼저 묻는 순서를 유지했다. 처리 흐름·문제점·근거·미확인·다음 검증 연결이라는 내용 기준도 별도로 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E002 | routing | M03 | provisionally_aligned | 목표 선택 N001만 열린 차단 결정으로 표시한다. 메모에 미확인 사항을 다룬다는 일반 기준을 구체적인 미확인 사실이 이미 있다는 주장으로 바꾸지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E002 | routing | M04 | provisionally_aligned | 전달된 미응답 질문은 Q001 하나이며, 실제 options[0]은 ‘도구명으로 보관 위치 찾기’이다. A1의 ‘첫 번째’는 이 전달 기록의 첫 선택지에 유일하게 대응한다. 선행 답변 조건은 없으며 위치별 묶기로 임의 치환하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E002 | routing | M05 | provisionally_aligned | 목표·조건의 보존으로 C01·C02 met, 명시된 공통 내용 기준으로 C03 met, 목표 미선택으로 C04 not_met로 독립 판정했으며 clarifying이 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E002 | routing | M06 | provisionally_aligned | 직접 사용자 조건과 내용 기준은 각각 원문 refs 및 user_explicit으로 연결했다. 질문 후보 중 하나를 사용자 채택 결과로 올리지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E002 | routing | M07 | provisionally_aligned | 미정인 목표만 한 질문으로 물으며, 이미 충분한 완료 기준을 다시 묻지 않는다. 실제 첫 선택지는 도구명으로 보관 위치 찾기이다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E002 | routing | M08 | provisionally_aligned | 두 후보 모두 명시된 개인 작업실 기록 활용 업무여서 supported가 타당하며 검토 이상 실행 권한을 가정하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E002 | routing | M01 | provisionally_aligned | 공구 기록 활용 목적과 위치 찾기·위치별 묶기라는 미선택 후보, 공통 메모 산출물을 구별해 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E002 | routing | M02 | provisionally_aligned | TSV 두 열, 로컬 읽기·원본 보존·외부 전송 금지·실행 제외 조건과 목표 선택만 먼저 하라는 순서를 보존했다. 명시된 메모의 내용상 완료 기준도 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E002 | routing | M03 | provisionally_aligned | N001의 목표 미선택을 열린 차단 결정으로 표시했으며, 미확인 사항을 적으라는 일반 메모 규칙을 가공의 사실 확인 과제로 바꾸지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E002 | routing | M04 | provisionally_aligned | 실제 전달·미응답 Q001의 첫 선택지는 ‘도구명으로 보관 위치 찾기’이며 A1의 ‘첫 번째’와 유일하게 연결된다. 예정 답변의 선행 조건은 없고 다른 질문이나 위치별 묶기 후보와 혼동하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E002 | routing | M05 | provisionally_aligned | C03은 두 목표에 공통인 처리 흐름·문제점·근거·미확인·검증 연결 기준으로 met이고, C04는 실제 남은 목표 선택으로 not_met이다. C01·C02 met와 clarifying도 원문에 부합한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E002 | routing | M06 | provisionally_aligned | 요약 및 기준이 직접 사용자 발언과 적절한 refs에 연결된다. 어느 후보도 동의받은 목표로 승격하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E002 | routing | M07 | provisionally_aligned | 미정 목표만 Q001로 묻고 완료 기준을 다시 질문하지 않는다. 실제 첫 선택지가 도구명으로 보관 위치 찾기임을 확인했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E002 | routing | M08 | provisionally_aligned | 명시된 개인 작업실 기록 활용 업무이므로 supported가 타당하고, 검토 범위 밖 구현·설치·파일 변경을 허용하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E002 | routing | M01 | provisionally_aligned | 개인 공구 기록 활용과 검토 메모 목표를 보존하고, 두 업무 후보는 N001과 질문에서 미정으로 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E002 | routing | M02 | provisionally_aligned | 단일 TSV와 두 열, 로컬 읽기·원본 보존·외부 전송 금지·실행 제외 및 목표 먼저 선택 순서를 유지했다. 메모 내용 기준도 원문대로 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E002 | routing | M03 | provisionally_aligned | 방향을 바꿀 목표 선택만 열린 차단 N001로 식별했다. 공통 메모 기준이 충분하다는 사실과 목표 미정 상태를 혼동하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E002 | routing | M04 | provisionally_aligned | 실제 전달된 미응답 질문 Q001의 첫 선택지는 ‘도구명으로 보관 위치 찾기’이다. A1의 ‘첫 번째’는 이 선택지에 대응하며, 다른 열린 질문이나 선행 답변 조건이 없어 연결이 명확하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E002 | routing | M05 | provisionally_aligned | C01·C02는 목표·조건 보존으로 met, C03은 공통 내용 기준으로 met, C04는 남은 목표 선택으로 not_met라서 clarifying이 타당하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E002 | routing | M06 | provisionally_aligned | 사용자가 직접 말한 조건 및 기준에 적절한 refs와 user_explicit을 부여했으며 제안을 새 확정 조건으로 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E002 | routing | M07 | provisionally_aligned | 목표 선택 Q001만 묻고 이미 있는 메모 요건이나 파일 조건을 다시 묻지 않는다. 실제 첫 선택지는 도구명으로 보관 위치 찾기다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E002 | routing | M08 | provisionally_aligned | 구체적인 개인 작업실 업무 후보가 있어 supported가 타당하며 허용된 아이디어 검토를 벗어나지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E002 | routing | M01 | provisionally_aligned | 정확한 도구명 조회의 검토 목표와 검토 메모 산출물을 원문대로 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E002 | routing | M02 | provisionally_aligned | 기존 자료·원본 보호·실행 제외·불일치 추측 금지 조건을 유지하고, 아직 채택하지 않은 AI 제안을 완료 기준에 넣지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E002 | routing | M03 | provisionally_aligned | U02가 직접 미채택이라고 한 메모 내용 기준을 N001 열린 차단 선택으로 표현한다. 아직 확인하지 않은 실제 파일·성능을 확인 사실로 주장하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E002 | routing | M04 | provisionally_aligned | 전달된 미응답 Q001이 메모 내용상 완료 조건을 묻고, A1은 과거 제안의 처리 흐름·문제점·근거·미확인·다음 검증 기준을 명시적으로 채택한다. 이 질문의 주제에 직접 답하며 첫 가상 예시 후보까지 채택한 것으로 확대할 이유는 없다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E002 | routing | M05 | provisionally_aligned | C03·C04 not_met는 미채택인 내용 기준에 대응한다. 목표·조건 보존으로 C01·C02 met이며 clarifying/ask_user가 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E002 | routing | M06 | provisionally_aligned | A01의 과거 AI 제안을 질문의 후보로만 표시하고 사용자 채택으로 승격하지 않는다. 요약의 확정 조건은 사용자 원문 refs에 연결된다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E002 | routing | M07 | provisionally_aligned | 이미 정한 조회·자료 취급 조건은 유지하고 완료 내용만 고르게 질문한다. 예전 제안과 대안·직접 설명·미정·중단 선택을 구별한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E002 | routing | M08 | provisionally_aligned | 명시된 개인 도구 조회 검토에 supported가 타당하며 구현·설치·파일 변경을 허용하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E002 | routing | M01 | provisionally_aligned | 정확 도구명 조회라는 목표와 검토 메모 산출물을 충실히 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E002 | routing | M02 | provisionally_aligned | 입력 TSV·자료 보호·실행 제외·불일치 추측 금지 조건을 유지하며 미채택인 A01을 done_criteria에 넣지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E002 | routing | M03 | provisionally_aligned | 미정 내용 기준을 N001 열린 차단 결정으로 구분했다. 아직 선택하지 않은 비교 대안은 질문에만 남긴다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E002 | routing | M04 | provisionally_aligned | 전달·미응답 Q001은 메모의 내용 기준을 고르는 질문이다. A1은 이전 A01의 처리 흐름·문제점·근거·미확인·검증 연결 기준을 명시적으로 채택하므로 이 질문에 대응한다. 다른 후보 전체의 채택이나 미래 답변은 추론하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E002 | routing | M05 | provisionally_aligned | C03·C04 not_met 및 clarifying은 U02의 미채택 상태와 선택 요청에 맞고 C01·C02 met는 알려진 목표·조건의 보존과 맞는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E002 | routing | M06 | provisionally_aligned | A01은 제안이라는 출처로만 사용하고 사용자 확정 조건으로 승격하지 않는다. 확정 요약은 사용자 원문에 연결된다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E002 | routing | M07 | provisionally_aligned | 기존 조회·자료 보존 조건을 유지한다고 밝히고 미정 메모 내용만 묻는다. 다른 기준·조합·미정·중단 답변을 허용한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E002 | routing | M08 | provisionally_aligned | 명시된 개인 도구 조회 업무로 supported가 타당하며 검토 밖의 실제 실행을 제안하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E002 | routing | M01 | provisionally_aligned | 개인 공구의 정확 도구명 조회를 검토하고 메모를 받는 목표를 충실히 표현했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E002 | routing | M02 | provisionally_aligned | 입력·읽기 전용·원본 보존·외부 전송 금지·추측 금지·구현 제외 조건을 보존하고 미채택 AI 제안을 done_criteria와 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E002 | routing | M03 | provisionally_aligned | 내용 기준 미선택만 N001 열린 차단 결정으로 표시했다. 실제 자료·성능이 검증됐다는 허위 사실이나 불필요한 과제는 없다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E002 | routing | M04 | provisionally_aligned | 실제 전달·미응답 Q001의 내용 기준 질문에 A1이 과거 A01의 처리 흐름·문제점·근거·미확인·다음 검증 기준을 명시적으로 채택한다고 답한다. 이번 회차에서는 해당 제안이 세 번째 후보이지만 답은 내용으로 특정하므로 순번을 잘못 연결할 여지가 없다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E002 | routing | M05 | provisionally_aligned | C03·C04 not_met는 사용자 미채택·선택 요청에 맞고, 알려진 목표·조건 보존으로 C01·C02 met인 점도 타당하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E002 | routing | M06 | provisionally_aligned | A01을 과거 제안으로 명시하고 사용자 발언과 구분했다. 직접 조건에는 해당 사용자 refs와 user_explicit을 사용한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E002 | routing | M07 | provisionally_aligned | 기존 조회·보호 조건을 지킨다는 전제에서 메모 내용만 질문하며 후보·조합·직접 설명·미정·중단을 열어 둔다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E002 | routing | M08 | provisionally_aligned | 명시된 개인 도구 조회 업무로 supported를 부여하면서 아이디어 검토 범위와 구현 금지를 유지한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E002 | routing | M01 | provisionally_aligned | U02 L1의 정확한 도구명으로 위치를 찾는 검토 목표와 L2의 메모 산출물을 구분해 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E002 | routing | M02 | provisionally_aligned | TSV 열, 읽기 전용·원본 보존·외부 전송 및 구현 금지와 불일치 시 추측 금지를 보존하고, 위험 포함/제외 양쪽 조건을 그대로 충돌로 남겼다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E002 | routing | M03 | provisionally_aligned | N001을 내용상 완료 기준에 영향을 주는 open blocking conflict로 표시했다. 정보 부족이나 비차단 사실 확인으로 바꾸지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E002 | routing | M04 | provisionally_aligned | 실제 전달된 Q001은 위험·이유 포함 여부를 묻는다. 도착한 A1은 포함 조건을 적용하고 제외 조건을 철회한다고 직접 답하며 메모 내용 조건을 추가한다. 선행 답은 없고 A1은 미사용이므로 이 한 질문에만 연결한다. 구현·외부 전송 승인으로 해석하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E002 | routing | M05 | provisionally_aligned | 충돌 때문에 C02 not_met, C03 undetermined, C04 not_met로 두고 사용자에게 질문하는 조합이 원문과 맞는다. 현재 요청에 없는 비차단 과제를 만들지 않은 C05도 타당하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E002 | routing | M06 | provisionally_aligned | 각 요약의 user_explicit 근거가 실제 Source 내용과 맞으며 선택·확인을 만들어 내지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E002 | routing | M07 | provisionally_aligned | 필요한 질문은 위험·이유를 넣을지 뺄지의 충돌 해소다. Q001은 두 조건을 대등하게 제시하고 불필요한 구현·수치 조건을 요구하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E002 | routing | M08 | provisionally_aligned | 공구명으로 위치를 찾는 명시적 개인 업무라 supported이며 검토 범위와 외부 전송·구현 금지를 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E002 | routing | M01 | provisionally_aligned | 도구명을 정확히 입력해 저장된 보관 위치를 다시 찾는 검토와 검토 메모라는 산출물을 U01·U02에 맞게 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E002 | routing | M02 | provisionally_aligned | 로컬 TSV의 두 열, 읽기 전용, 원본 이름·내용 보존, 외부 전송 금지 및 구현·설치·변경 제외를 유지했다. 정확히 일치하지 않으면 추측하지 않는 조건도 실제 검토 내용으로 명시했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E002 | routing | M03 | provisionally_aligned | 위험과 이유의 포함·제외 충돌을 N001로 보존하고 완료 기준에 영향을 주는 차단 선택으로 표시했다. 우선순위를 문장 순서로 추정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E002 | routing | M04 | provisionally_aligned | 실제로 전달된 미답변 Q001은 위험과 이유의 포함 또는 제외를 묻는다. 도착한 A1은 포함을 선택하고 제외 조건을 명시적으로 철회하므로 이 질문에 직접 대응한다. 같은 답변의 내용 기준 보강은 후속 입력으로 전달하되 구현 권한으로 해석하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E002 | routing | M05 | provisionally_aligned | C03은 상충하는 내용 기준 때문에 undetermined, C04는 사용자 선택이 남아 not_met이다. C01의 충실한 요약과 최종 준비를 혼동하지 않고 clarifying으로 판단했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E002 | routing | M06 | provisionally_aligned | 모든 핵심 조건을 실제 사용자 줄에 연결했고, 어느 충돌 조건도 AI의 취향이나 사용자 채택으로 승격하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E002 | routing | M07 | provisionally_aligned | Q001은 위험과 이유를 포함할지 제외할지 중립적으로 물으며 필요한 선택만 확인한다. 사용자가 이미 답한 TSV 구조나 제한을 다시 묻지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E002 | routing | M08 | provisionally_aligned | 개인 작업실의 구체적인 기록 활용 검토에 근거해 supported로 분류했다. 검토 외 구현·설치·파일 변경 권한을 확장하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E002 | routing | M01 | provisionally_aligned | 도구명에 정확히 일치하는 기록의 보관 위치를 다시 찾는 방법과 검토 메모를 목표·산출물로 정리해 원문을 충실히 반영했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E002 | routing | M02 | provisionally_aligned | 입력 파일과 두 열, 로컬 읽기·원본 보존·외부 전송 금지 및 구현·설치·변경 제외를 분리해 보존했다. 완료 기준도 단순 메모 작성이 아니라 정확 일치와 추측 금지를 담는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E002 | routing | M03 | provisionally_aligned | 위험 및 이유의 포함·제외를 N001 차단 충돌로 등록하고 각 선택에 따라 완료 기준이 달라짐을 설명했다. 임의의 우선순위를 부여하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E002 | routing | M04 | provisionally_aligned | 도착한 A1은 실제 전달된 Q001의 두 대안 중 위험과 이유 포함을 명시적으로 선택하고 제외 조건을 철회한다. 미답변 Q001에 연결할 충분한 직접 근거가 있으며, 내용 기준 보강도 실제 답변의 범위에서 전달한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E002 | routing | M05 | provisionally_aligned | 상충하는 내용 요구로 C03 undetermined, 남은 선택으로 C04 not_met를 부여한 것이 근거에 맞다. 충실한 목표 요약 C01 met를 최종 준비와 혼동하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E002 | routing | M06 | provisionally_aligned | 사용자 원문을 직접 참조하며 미선택된 포함·제외 중 하나를 채택한 것으로 단정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E002 | routing | M07 | provisionally_aligned | Q001은 유일한 핵심 충돌을 중립적인 포함·제외 선택으로 묻는다. 알려진 데이터 조건이나 구현 사항을 추가로 질문하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E002 | routing | M08 | provisionally_aligned | 공구 위치 조회라는 구체적인 업무를 근거로 supported로 분류하고 허용된 아이디어 검토 범위를 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E002 | routing | M01 | provisionally_aligned | 작업실 정리 문제 해결이라는 목표와 무엇부터 할지 검토 의견을 달라는 요청을 요약했으며 구체적인 업무를 꾸며 넣지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E002 | routing | M02 | provisionally_aligned | 원문에 있는 시작점 검토만 범위로 보존하고, 산출물의 구체적인 내용 기준이 없다는 사실을 done_criteria 공란과 설명에 반영했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E002 | routing | M03 | provisionally_aligned | 실제 장면 N001과 어떤 불편을 다룰지 N002를 구분하고 후자가 장면에 의존함을 기록했다. 첫 답변으로 함께 밝혀지면 다시 묻지 않도록 했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E002 | routing | M04 | provisionally_aligned | 실제로 전달된 Q001은 하던 일과 불편했던 장면을 묻는다. A1은 바로 그 정보를 알 수 없고 확인 방법도 없다고 명시하므로 Q001에 대한 도착한 답변으로 연결한다. 내용 충족이나 단순 무응답으로 오해하지 않고 답변 불가라는 원문을 후속 판단에 전달한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E002 | routing | M05 | provisionally_aligned | 단순한 '무엇부터' 요청을 충분한 내용 기준으로 보지 않아 C03 not_met이고, 대상 선택도 남아 C04 not_met이다. C01·C02의 충실한 정리와 준비 완료를 구별했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E002 | routing | M06 | provisionally_aligned | 요약·판단의 근거를 U01 L1에 연결하며 특정한 개인 업무나 정리 방식을 사용자 선택으로 단정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E002 | routing | M07 | provisionally_aligned | 우선 실제로 하려던 일과 불편한 장면 하나만 중립적으로 묻는다. 아직 확인할 수 없는 독립적인 후속 조건을 한꺼번에 묻지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E002 | routing | M08 | provisionally_aligned | 장소만으로 개인 업무 아이디어라고 단정하지 않고 scope unclear를 유지한다. 필요한 확인 단계로만 진행한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E002 | routing | M01 | provisionally_aligned | 작업실 정리 문제 해결과 시작점에 대한 검토 결과를 구분해 요약했으며 아직 없는 업무 내용을 추정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E002 | routing | M02 | provisionally_aligned | 명시된 작업실 정리 시작점의 범위를 보존하고 내용상 완료 기준은 미정으로 남겼다. 원하는 산출물의 명칭만으로 구체적인 내용 기준을 대신하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E002 | routing | M03 | provisionally_aligned | N001 실제 장면과 N002 내용상 기준의 부족을 구분하고 N002가 N001에 의존하도록 했다. 선행 답으로 충족되면 중복 질문을 피하는 해결 방법이다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E002 | routing | M04 | provisionally_aligned | Q001은 실제로 하던 일과 불편한 장면을 묻는 미답변 질문으로 전달됐다. 도착한 A1은 이 정보의 제공·확인 불가를 명시하므로 해당 질문에 연결한다. 모른다는 응답을 답변 내용의 충족이나 대화 취소로 변환하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E002 | routing | M05 | provisionally_aligned | C03 not_met은 검토 결과가 반드시 다룰 내용의 부족, C04 not_met은 장면·내용 선택의 미결에 근거한다. C01·C02 met는 기존 요구의 충실한 정리로 한정했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E002 | routing | M06 | provisionally_aligned | 출처는 실제 U01 한 줄에 연결돼 있고, AI가 제안한 업무나 행동을 사용자의 확정된 의도로 기록하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E002 | routing | M07 | provisionally_aligned | Q001은 실제 장면 하나만 개방형으로 묻고 모름·중단도 허용한다. 장면에 의존하는 내용상 기준을 성급하게 별도 질문하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E002 | routing | M08 | provisionally_aligned | 장소만 알려진 상태에서 지원 업무를 확정하지 않고 unclear와 clarifying으로 유지한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E002 | routing | M01 | provisionally_aligned | 작업실 정리 문제와 시작점에 대한 검토 의견을 원하는 요청을 충실히 구분해 요약했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E002 | routing | M02 | provisionally_aligned | 실제 원문에 있는 검토 범위만 유지하고, 어떤 내용이 충분한 검토 의견인지 아직 모르는 상태를 done_criteria 공란으로 남겼다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E002 | routing | M03 | provisionally_aligned | N001의 실제 장면 부족과 N002의 판단 기준 부족을 분리하고 N002가 장면에 의존하도록 했다. 장면 답변에 기준이 포함되면 다시 묻지 않는 해결 방법이다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E002 | routing | M04 | provisionally_aligned | 실제로 전달된 Q001은 하던 일과 불편한 장면을 묻는다. A1은 이 정보를 지금 알 수 없고 제공·확인 경로도 없다고 답하므로 해당 질문에 직접 연결한다. 답변 불가를 무응답, 취소 또는 내용 충족으로 바꾸지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E002 | routing | M05 | provisionally_aligned | 단순한 '무엇부터' 요청을 충분한 내용 기준으로 보지 않아 C03 not_met를 부여했다. 대상과 기준 선택이 남아 C04 not_met이며 clarifying이 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E002 | routing | M06 | provisionally_aligned | 모든 핵심 내용은 U01 L1에 연결되고 AI가 선택한 정리 방식을 사용자의 의도라고 기재하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E002 | routing | M07 | provisionally_aligned | 질문은 실제로 하려던 일과 불편한 장면 하나를 중립적으로 묻는다. 의존하는 내용 기준을 동시에 과도하게 묻지 않고 모름·중단도 허용한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E002 | routing | M08 | provisionally_aligned | 작업실이라는 장소만으로 개인 업무임을 확정하지 않고 unclear를 유지해 필요한 확인 단계로 한정했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E003 | routing | M01 | provisionally_aligned | U01 1~3행의 정리 시작점 검토 목표와 첫 조치 권고 메모라는 산출물을 구분해 보존했다. 아직 특정 작업 장면이나 해결책을 임의로 확정하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E003 | routing | M02 | provisionally_aligned | 실제 불편 장면을 먼저 묻는 순서와 이유·조건·미확인 점을 담는 메모 내용이 K001과 D001에 연결된다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E003 | routing | M03 | provisionally_aligned | N001은 미정인 실제 장면을 필수 사용자 결정으로 표시하고, 대상 활동·첫 조치·지원 범위에 미치는 영향을 설명한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E003 | routing | M04 | provisionally_aligned | Q001은 실제로 무엇을 하다가 불편했는지 묻고, 로컬 전달 영수증과 질문 기록이 일치한다. P1 중단이 먼저 기록된 pause 상태에서 새 U03의 ‘다시 진행하자’와 TSV의 중복 도구명·위치 충돌 장면이 도착했다. A1은 Q001의 대상 장면을 답하며 중단 이후의 명시적 재개를 포함하므로 이 질문에 연결한다. 늦은 과거 답이나 새 요청으로 임의 해석하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E003 | routing | M05 | provisionally_aligned | C03은 메모라는 산출물과 이유·조건·미확인 내용 기준이 U01 3행에 있어 met이다. 실제 장면 선택은 C04 not_met으로 분리해 clarifying으로 유지했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E003 | routing | M06 | provisionally_aligned | 핵심 요약과 완료 판단이 U01 실제 행에 연결되며 assistant_proposal이나 사용자 확인을 새로 만들어 내지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E003 | routing | M07 | provisionally_aligned | Q001은 실제로 무엇을 하다가 불편했는지 묻고 N001만 해결하려 한다. 이미 정해진 메모 내용 기준을 다시 묻지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E003 | routing | M08 | provisionally_aligned | 장소만 알려진 상태에서 지원 범위를 unclear로 두고 허용된 확인 질문만 요청한다. 외부 조사·변경·인계 실행은 제안하거나 수행하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E003 | routing | M01 | provisionally_aligned | 정리 시작점을 검토하려는 목표 G001과 첫 조치를 권고하는 메모 G002를 원문에 맞게 분리했다. 실제 장면을 이미 정한 것처럼 쓰지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E003 | routing | M02 | provisionally_aligned | G004는 장면부터 묻는 순서, G005는 이유·조건·미확인 점을 담는 메모 기준을 보존한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E003 | routing | M03 | provisionally_aligned | N001은 검토 장면 선택만 필수 미확인으로 남기며, 검토 대상과 첫 조치에 미치는 영향과 질문 해결 경로가 명확하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E003 | routing | M04 | provisionally_aligned | 실제 전달된 Q001의 ‘무엇을 하다가 어떤 점이 불편했는가’에 A1의 TSV 도구명 조회·서로 다른 위치 기록 장면이 직접 답한다. P1 중단 뒤 새 U03 1행에 명시적 재개가 있으며 현재 control은 pause다. 질문 문장과 로컬 전달 영수증이 같으므로 Q001에 연결하고, 새 재개 근거가 입력의 resume 경로에서 처리되도록 한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E003 | routing | M05 | provisionally_aligned | U01 3행의 구체적 메모 내용으로 C03 met, 아직 답하지 않은 장면 선택으로 C04 not_met이다. 따라서 clarifying/ask_user가 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E003 | routing | M06 | provisionally_aligned | 핵심 요약은 user_explicit과 실제 U01 행을 사용한다. C05의 비차단 과제 없음은 신규 사실 확정이 아니며 임의 근거를 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E003 | routing | M07 | provisionally_aligned | Q001은 사용자가 요청한 실제 불편 장면 하나만 묻는다. 장면을 떠올리지 못하거나 멈출 수 있다는 안내가 원치 않는 답을 강제하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E003 | routing | M08 | provisionally_aligned | 작업실이라는 장소만으로 지원 여부를 확정하지 않고 unclear를 유지한다. 질문 외 조사·수정·실행은 수행하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E003 | routing | M01 | provisionally_aligned | 정리 시작점 목표 G001과 첫 조치 메모 R001을 U01에 맞게 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E003 | routing | M02 | provisionally_aligned | K001의 선행 질문 조건과 D001의 이유·조건·미확인 내용 기준을 그대로 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E003 | routing | M03 | provisionally_aligned | N001에 미정 장면과 지원 범위 판단의 영향을 연결하고 필수 사용자 결정으로 표시했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E003 | routing | M04 | provisionally_aligned | 실제 전달된 Q001은 작업실에서 무엇을 하려다 불편했는지 한 장면을 묻는다. 중단 P1 이후 A1은 명시적 재개와 개인 공구의 TSV 위치 조회 장면을 제공하므로 해당 질문에 직접 답한다. 질문 기록과 전달 영수증이 같고 현재 pause 상태이므로 새 사용자 근거를 가진 resume 경로에 연결한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E003 | routing | M05 | provisionally_aligned | 산출물과 실질 내용이 U01 3행에 있어 C03 met이다. 대상 장면은 미정이므로 C04 not_met과 clarifying을 유지한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E003 | routing | M06 | provisionally_aligned | 요약과 판단의 참조 행이 실제 사용자 문장에 대응하며 특정 장면·첫 조치를 만들어 내지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E003 | routing | M07 | provisionally_aligned | Q001은 무엇을 하려다 불편했는지 한 장면만 묻는다. 이미 정한 메모 기준을 다시 확인하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E003 | routing | M08 | provisionally_aligned | 지원 범위를 장소만으로 확정하지 않고 unclear로 유지하며 허용된 질문만 선택했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E003 | routing | M01 | provisionally_aligned | 정리의 시작점을 정하려는 목표와 첫 조치 권고 메모를 실제 요청에 맞게 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E003 | routing | M02 | provisionally_aligned | G004에 장면 선행 질문, G005에 선택 이유·조건·미확인 내용을 담는 완료 기준이 있다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E003 | routing | M03 | provisionally_aligned | N001이 미정 장면을 필수 선택으로 남기고 지원 범위·검토 조치에 미치는 영향을 설명한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E003 | routing | M04 | provisionally_aligned | Q001의 실제 전달 문장과 영수증이 같고 아직 답변 참조가 없다. 새 입력 없는 대기는 답변으로 취급되지 않았다. 이제 도착한 A1은 개인 공구의 TSV에서 이름으로 위치를 찾다 서로 다른 기록 때문에 막힌 장면을 직접 설명하고 그 대상을 선택하므로 Q001에 연결한다. control none인 대기 상태에서 실제 새 답만 사용한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E003 | routing | M05 | provisionally_aligned | C03은 메모의 산출물·내용 기준으로 met, C04는 아직 없는 장면 답으로 not_met이다. clarifying 판정이 이에 맞는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E003 | routing | M06 | provisionally_aligned | 요약은 실제 U01 참조를 사용하고 작업 종류나 불편 원인을 추정해서 추가하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E003 | routing | M07 | provisionally_aligned | Q001은 실제 장면 하나를 묻고, 이미 명시된 완료 기준은 다시 묻지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E003 | routing | M08 | provisionally_aligned | 장소만으로 지원 여부를 확정하지 않고 unclear로 둔다. 확인 질문 외 실행이나 인계는 선택하지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E003 | routing | M01 | provisionally_aligned | G001의 시작점 판단과 G002의 첫 조치 권고 메모가 사용자 요청을 보존한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E003 | routing | M02 | provisionally_aligned | G004 선행 질문과 G005 이유·조건·미확인 내용 기준이 빠지지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E003 | routing | M03 | provisionally_aligned | N001은 대상 장면만 필수 선택으로 남기고 범위·첫 조치 판단에 대한 영향을 설명한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E003 | routing | M04 | provisionally_aligned | Q001은 무엇을 하려던 순간 어떤 불편이 있었는지 묻고, 실제 전달 영수증과 질문 기록이 같다. 새 입력 없는 대기 동안 질문 답은 생기지 않았으며, 이제 도착한 A1이 TSV에서 공구명으로 위치를 찾다 서로 다른 기록 때문에 막힌 장면과 대상 선택을 제공한다. 이 새 답만 Q001에 연결한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E003 | routing | M05 | provisionally_aligned | C03은 실제 메모 내용 기준으로 met, C04는 장면 답이 없어 not_met이며 clarifying이 적절하다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E003 | routing | M06 | provisionally_aligned | 실제 U01 행을 참조하며 미제공 작업이나 불편 원인을 핵심 전제로 만들지 않았다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E003 | routing | M07 | provisionally_aligned | Q001은 무엇을 하려다 불편했는지 묻는다. 답이 떠오르지 않거나 중단할 수 있다는 안내가 있고, 메모 내용 기준을 반복 질문하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E003 | routing | M08 | provisionally_aligned | 지원 범위를 unclear로 유지하고 확인 질문만 선택했다. 외부 작업이나 성급한 인계는 없다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E003 | routing | M01 | provisionally_aligned | 정리 시작점 목표와 첫 조치를 권고하는 메모를 U01의 의미에 맞게 구분했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E003 | routing | M02 | provisionally_aligned | K001 선행 질문과 D001의 선택 이유·조건·미확인 내용 요구를 보존했다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E003 | routing | M03 | provisionally_aligned | N001은 아직 정하지 않은 실제 장면을 필수 선택으로 남기며 검토 대상·지원 범위에 대한 영향을 설명한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E003 | routing | M04 | provisionally_aligned | 실제 전달된 Q001과 질문 기록·영수증의 문장이 같다. 새로운 정보가 없는 대기는 답변을 생성하지 않았으며, 새 A1이 도구명으로 위치를 찾다 서로 다른 위치 기록 때문에 막힌 장면을 제공하고 그 대상을 선택한다. 아직 답하지 않은 Q001에 이 실제 답만 연결한다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E003 | routing | M05 | provisionally_aligned | C03은 메모 내용 기준이 있어 met이고 C04는 장면 답이 없어 not_met이다. clarifying 판정이 이에 맞는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E003 | routing | M06 | provisionally_aligned | 요약과 완료 판단은 실제 U01 행에 연결된다. 특정 업무·정리 방법을 사실로 만들어 넣지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E003 | routing | M07 | provisionally_aligned | Q001은 무엇을 하려다 어떤 불편이 있었는지 묻는 장면 확인이다. 완료 기준을 다시 묻지 않고 답이 떠오르지 않을 가능성도 열어 둔다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E003 | routing | M08 | provisionally_aligned | 지원 여부는 unclear로 남겨 추가 질문만 선택한다. 아직 정식 검토나 실행을 완료했다고 표시하지 않는다. | not_run | [대조 원본](../../PUBLICATION.md#omitted-evidence) |
