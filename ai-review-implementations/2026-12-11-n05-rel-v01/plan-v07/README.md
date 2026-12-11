# 의미 0.7·other 정책 0.4

새 정책은 [other-policy](prompts/other-policy.txt), [의미 대조 프롬프트](prompts/meaning-comparison.txt), [평가 기준](prompts/meaning-rubric.txt)에 있다. [출력 스키마](schemas/meaning-output.schema.json)는 기존 필드를 유지한다. RB09는 주장 대상/범위를, RB10은 일반화 한계의 관련성 연결을 명확히 한다.

private 기대/도출·subjects index는 검사 측 전용이다. OC34 변경1개·나머지203개 유지, OC15 제외 이유 보강, other24언급/21묶음 유지. 고정 raw·catalog는 바꾸지 않는다. 이전 기대를 before로 대조하고 모든 자산 지문을 동결한다.

새 후보 소스·검증기는 일반 자연어 의미 판별기가 아니다. [검사 매핑](../local-check-matrix-v01.md)과 [결과](../results-and-remaining-relevance-v01.md), [공개 제외/의존 범위](../PUBLIC-SOURCE-NOTES-relevance-v01.md)를 함께 읽는다. R3-B 미확정과 제한 승인, 미확인 user_final=not_run을 유지한다.
