# 저장 원결과 독립 감사

**감사 실패**. 서비스·검색·점수 함수 호출은 모두 0회다. 감사 통과는 원결과·원장·참조 계산의 일치를 뜻하며 의미 정확성의 보증은 아니다.

한계:

- 감사 실행 중 오류가 발생했으며 최초 실패 자료를 보존했다.

감사 실패 항목:

- input_normalization: preservation covers original QA and all routed source artifacts
- authorship: metadata original source package contains only source documents and basic provenance
- audit_harness_exception: complete actual audit

상세 근거와 모든 실패는 같은 이름의 JSON에 보존했다.
