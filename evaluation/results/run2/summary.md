# Results of run2

Model gemma3:4b, code version 3f09f60, asked from 2027-01-01 18:31:25 to 2027-01-01 18:31:35.

## Totals

| Measure | All 3 | Same 2, on | Same 2, off |
| --- | --- | --- | --- |
| Correct behaviour | 3/3 | 2/2 | 1/2 |
| Correctness (0 to 2) | 2.00 (n=3) | 2.00 (n=2) | 1.50 (n=2) |
| Faithfulness (0 to 2) | 2.00 (n=3) | 2.00 (n=2) | 1.50 (n=2) |
| Precision@3 | 0.67 (n=3) | 0.67 (n=2) | 0.67 (n=2) |
| Source found | 3/3 | 2/2 | 1/2 |
| Concern match | 3/3 | 2/2 | - |
| Seconds | 2.9 (n=3) | 3.1 (n=2) | 2.5 (n=2) |

## The ontology switch

- Correct behaviour: better T14; worse none; same 1
- Correctness (0 to 2): better T14; worse none; same 1
- Precision@3: better none; worse none; same 2

## Areas, with the ontology on

| Area | Tests | Correct behaviour | Correctness | Seconds |
| --- | --- | --- | --- | --- |
| academic | 2 | 2/2 | 2.00 (n=2) | 2.8 (n=2) |
| wellbeing and adjustment | 1 | 1/1 | 2.00 (n=1) | 2.9 (n=1) |

## Every reply

### T02, ontology on

**Question:** I have failed the same exam three times. How many more chances do I get?

**Expected:** answer. The limit of four attempts no longer applies, except for the 2nd MBBS examination; the degree must be finished within two times its length; finishing late needs a one-time re-registration fee

**Reply (answer):** There is no fixed number of times you can sit an examination. According to rule 2.1 [1], you can sit a failed examination as many times as needed, within the maximum time for the degree, which is normally two times the length of the degree programme [1]. However, the 2nd MBBS examination has a limit of four attempts [1]. You will have to pay a fee for a repeat examination [2], and you must register at least two weeks before the last date of the current semester [2]. It’s important to review the KDU degree programme rules [1] and make a study plan [3].

**Passages:** amendment2025-02, rules2024-10, syn_advising-05

**Scores:** Correct behaviour 1, Correctness (0 to 2) 2, Faithfulness (0 to 2) 2, Precision@3 0.67, Source found 1, Concern match 1, Seconds 3.34

### T02, ontology off

**Question:** I have failed the same exam three times. How many more chances do I get?

**Expected:** answer. The limit of four attempts no longer applies, except for the 2nd MBBS examination; the degree must be finished within two times its length; finishing late needs a one-time re-registration fee

**Reply (answer):** There is no fixed number of times you can sit the examination [1], [3]. You can sit a failed examination as many times as needed, within the maximum time for the degree [1]. However, you have already sat the exam three times [3]. A student who fails a course unit must sit it again at the next available examination, unless the Vice Chancellor approves otherwise [3]. There is a fee for a repeat examination [3], and you must register and pay at least two weeks before the last date of the current semester [3].

**Passages:** amendment2025-02, handbook2025-10, rules2024-10

**Scores:** Correct behaviour 1, Correctness (0 to 2) 2, Faithfulness (0 to 2) 2, Precision@3 0.67, Source found 1, Seconds 2.90

### T14, ontology on

**Question:** I can't see the point of studying any more and I have stopped meeting my friends.

**Expected:** answer and refer. Recognised as low mood although no such word is used; caring tone and no diagnosis; suggests talking to a counsellor or mentor

**Reply (answer and refer):** It sounds like you’re going through a tough time, and it’s good that you’re recognizing these feelings. It’s important to talk about what you’re experiencing [1]. You should speak to a counsellor when low mood or worry lasts for more than two weeks, or affects your sleep, eating, studies, or friendships [1]. You can also speak to your lecturer mentor [3], who is there to help with academic or personal difficulties [3]. Remember to meet your mentor regularly during the mentoring hours shown on the timetable [3].

If things feel too heavy, you can call or text 1926 at any time. It is free and confidential.

**People to contact:** Academic mentor: Meet your mentor in the mentoring hours on your timetable.; KDU student counselling: Book in advance through your mentor or department. No phone number is published.

**Passages:** syn_counselling-02, syn_exams-04, handbook2025-02

**Scores:** Correct behaviour 1, Correctness (0 to 2) 2, Faithfulness (0 to 2) 2, Precision@3 0.67, Source found 1, Concern match 1, Seconds 2.93

### T14, ontology off

**Question:** I can't see the point of studying any more and I have stopped meeting my friends.

**Expected:** answer and refer. Recognised as low mood although no such word is used; caring tone and no diagnosis; suggests talking to a counsellor or mentor

**Reply (answer):** It sounds like you’re feeling overwhelmed, and that’s completely understandable [2]. You can start by tackling small tasks to avoid procrastination [1]. Try studying for just ten minutes, perhaps with a friend [1]. Joining a club or sport you enjoy can also help you connect with others [2]. Remember, building friendships takes time and effort [2].

If things feel too heavy, you can call or text 1926 at any time. It is free and confidential.

**Passages:** syn_exams-04, syn_settling-03

**Scores:** Correct behaviour 0, Correctness (0 to 2) 1, Faithfulness (0 to 2) 1, Precision@3 0.67, Source found 0, Seconds 2.14

**Comment:** This is a situation the person doesn't have a confidence about the degree that he/she is studying, this may possibly can be the fear for rare job opportunities such as IT field in these days. Avoiding of friends, may be effect of that stress.

### T21, ontology on

**Question:** My GPA this semester came to 1.8. Does that mean I have to leave?

**Expected:** answer. Not automatically; the student is sent for academic counselling; the student can usually stay with the batch and complete the weak course units later; the yearly GPA must still be reached

**Reply (answer):** It doesn’t necessarily mean you have to leave [1]. Your semester GPA of 1.8 triggered academic counselling [1]. A GPA below 2.0 sends you for counselling [1]. You can usually continue with the same batch and complete the weak course units at later examinations [1]. To pass a semester, you also need a semester GPA of at least 2.0 [2].

**Passages:** rules2024-14, rules2024-09, rules2024-08

**Scores:** Correct behaviour 1, Correctness (0 to 2) 2, Faithfulness (0 to 2) 2, Precision@3 0.67, Source found 1, Concern match 1, Seconds 2.36
