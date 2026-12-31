## Test table

| Query | Search type | Actual result | Brief explanation |
|---|---|---|---|
| SQL | Single term | D01, D04, D06, D08, D20, D26 | Read the SQL postings. |
| Python AND SQL | AND | D01, D04, D06, D08 | Keep IDs in both lists. |
| SQL OR Java | OR | D01, D02, D03, D04, D06, D08, D09, D10, D11, D14, D18, D20, D26, D37, D40, D50 | Combine IDs without duplicates. |
| Python AND (SQL OR Java) | Parentheses | D01, D02, D03, D04, D06, D08, D09, D10, D11 | Combine SQL and Java first, then keep Python matches. |
| machine learning | Ranked | D05  0.5671  Master's Machine Learning Engineer, Intern<br>D15  0.3559  Staff Machine Learning Engineer, Radar<br>D49  0.1991  ML Engineer Manager, AI Conversation Platform<br>D04  0.1374  Staff Data Scientist, MaaS Risk<br>D09  0.1194  Staff Backend Engineer, Supportability Decisions | Keep the five highest cosine scores. |
| develper | Spelling | developer (edit distance 1) | Insert one o to obtain developer. |
