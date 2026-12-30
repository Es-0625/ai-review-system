추가 저장 산출물 점검의 첫 inline Python 실행은 종료 1이었다. 실패 metadata와 stderr를 각각 `TASK05-SPEC-ARTIFACT-ATTEMPT-v01.json`, `TASK05-SPEC-ARTIFACT-ATTEMPT-v01.stderr.log`로 보존했다. 이 실행은 제품 코드·테스트·모델을 실행하거나 제품 자료를 변경하지 않았고, 성공 산출물 파일은 만들지 않았다.

검토자가 넣은 다음 assertion이 `generic_format_failure`에서 실패했다.

```python
assert e['actual_model_calls']==0 and e['automatic_retries']==0
```

원자료는 `actual_model_calls=null`, `automatic_retries=0`이었다. 나머지 네 평가의 집계 호출 값은 0이다. 불완전한 실행 영수증을 가진 개별 제품 평가는 집계 호출 수를 알 수 없음인 null로 유지한다. 모델 없는 검사 프로세스의 guard가 금지된 dispatch 0회를 확인한다는 사실과 구별해야 한다. null을 0으로 바꾸지 않으며, 이 실패는 제품 회귀가 아니라 검토자 검증기의 잘못된 집계 가정이다.

`TASK05-SPEC-ARTIFACT-CHECK-v02.py`는 검토 처리만 고쳐 해당 형식 실패의 null과 나머지 네 평가의 0을 각각 요구한다. 제품·원자료·검사 실행 기록은 바꾸지 않는다. 보완 실행의 결과는 별도의 `TASK05-SPEC-ARTIFACTS-v01.json`에 기록한다.
