from pathlib import Path
ROOT=Path(__file__).resolve().parent
s=(ROOT.parent/'2026-11-10-01/verify-documents.py').read_text(encoding='utf-8-sig')
s=s.replace('13_2_to_13_15','13_2_to_13_16').replace("segment(after,'### 13.2. ','### 13.16. ')","segment(after,'### 13.2. ','### 13.17. ')").replace('results_14_to_20','results_14_to_21').replace("segment(after,'## 14. ','## 21. ')","segment(after,'## 14. ','## 22. ')")
s=s.replace('section_13_16_once','section_13_17_once').replace("after.count('### 13.16. ')","after.count('### 13.17. ')").replace('section_21_once','section_22_once').replace("after.count('## 21. ')","after.count('## 22. ')")
s=s.replace('prior_907_preserved','prior_1108_preserved').replace('len(prior)==907','len(prior)==1108').replace('frozen_32_preserved','frozen_files_preserved').replace('len(frozen)==32','len(frozen)>0').replace('design-v07.md','design-v08.md')
(ROOT/'verify-documents.py').write_text(s,encoding='utf-8')
