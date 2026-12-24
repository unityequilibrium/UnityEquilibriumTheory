# Literature map: organs that follow food and use, and what they say about PW1 and PW2

Drafted by Claude Opus 5.6 on the author's word ("หาข้อมูลเลย", 2026-12-23). Exploration, not a test: no card, no verdict.
Read through open databases and open copies; how far each source was read is stated. Nothing was downloaded into the repository.

## สรุปภาษาไทย

- กฎฝั่งรับ (PW2) บอกว่าตอนไม่มีอาหาร ทางรับมีแต่หด และจะโตกลับได้ช้า ลำไส้จริงกลับมาเร็วกว่านั้นมาก หนูที่เยื่อบุหายไป 60% กลับมาครบใน 3 วัน กฎเราต้องใช้อย่างน้อยราว 22 วันถ้ากินเท่าเดิม
- เหตุที่ผิด: ลำไส้หนูสร้างใหม่วันละ 136% ของตัวเอง และตอนอดยังสร้างอยู่วันละ 105% ร่างกายจ่ายสร้างต่อจากพลังงานที่เก็บไว้ ขนาดที่ลดลงช้าจึงเป็นผลต่างของการสร้างกับการสลาย ไม่ใช่ความเร็วที่มันสลายจริง
- กบอดอาหาร 22 วันกับ 5 เดือน ลำไส้เหลือใกล้กัน (0.28 กับ 0.22 กรัม) คือหดแล้วหยุด ตรงกับ "ทางที่ถูกเลี้ยงไว้ให้พร้อม" ที่คุยกับผู้เขียนไว้ แต่ผมไม่ได้ใส่ในสมการ PW2

## 1. The field

- Digestive organs follow intake in birds, snakes, frogs, rodents (McWilliams and Karasov 2014, abstract; Secor 2005, abstract).
- Optimal organ size: van Gils and others on the gizzard of red knots (abstracts). Turnover of tissue as making against breaking down is standard in protein metabolism. No first-order model of organ size driven by food was found in one day of search; that is a statement about the search.
- Growth in pythons is partly swelling and fat uptake of cells, not only new tissue (Lignot, Helmstetter and Secor 2005, open copy q-bio/0611019), and is cheap: snakes fed often or rarely grew alike and used about the same oxygen (Last et al. 2025, part of the page read, three snakes per group for oxygen).

## 2. Numbers read (all SEEN, so usable only for exploration)

| System | Fed | After the fast | After the return of food | Source, how far read |
|---|---|---|---|---|
| Rat, jejunal mucosa | 1 | 0.48 (phase II), 0.40 (phase III, 8 days on average) | "as fast and complete after only 3 days" | Dunel-Erb 2001, abstract; days from Habold 2005, open copy |
| Rat, whole intestine | 1 | 0.70, 0.60 | same | same |
| Frog (Xenopus), wet intestine | 0.54 +- 0.06 g | 0.28 +- 0.01 (22 d), 0.22 +- 0.01 (5 months) | 0.41 +- 0.03 after 1 day (21 d fast) | PMC4721045, Table 1 |
| Python, small intestine | - | 1 (30 d fast) | 1.47 at 12 h, about 2 at day 3 | Lignot et al. 2005, text |
| Mouse, intestine | 1 | 0.5 within 72 h of fasting | - | GSE8019, abstract |
| Rat, jejunal mucosa, protein made per day | 136 % | 105 % after 2 days | - | PMC1186525 (1979), abstract |
| Red knot, gizzard, hard and soft food | 1 | 0.60 within 8.5 d | 1.47 within 6.2 d | Dekinga et al. 2001, abstract |

## 3. Against PW2 (C_WAYS_IN_ARE_STORES)

PW2 lets the way in fade at the clock k when nothing comes in, and closes the gap at (1-s) k or slower when the same food is back.
So without any free number: time to return from f to g is at least ln((1-f)/(1-g))/ln(1/f) times the length of the fast.

| | k from the fast | after refeeding, PW2 at most | seen | food needed to match |
|---|---|---|---|---|
| Rat mucosa | 0.115 per day | 0.57 at 3 d | complete (0.95 used) | 2.3 times the old food or more |
| Rat intestine | 0.064 per day | 0.67 at 3 d | complete (0.95 used) | 2.6 times or more |
| Frog intestine | 0.031 per day | 0.53 at 1 d | 0.76 | 8 times or more |
| Frog, 5 months | same | 0.006 g | 0.22 g | - |

The rule as written does not describe guts. "Complete" is read as 95 % by us; overeating after the fast was not found in what was read and
would explain part of the rat, not of the frog's five months. Wet weight may hold water and food.

## 4. What is wrong and what the author's words already said

[AI] PW2 sets building to zero when no food passes. In the gut tissue is remade about once a day and a fast lowers this only from 136 % to
105 % per day: the body pays from its own store. The slow loss is the difference of making and breaking, not the clock of breaking. The
rule agreed in words had "some ways are kept ready"; it was not put into the equation. With an upkeep u paid from the main store,

    dx/dt = q G + u - k x,   floor u/k in a fast,   and the loss and the return share the fast clock k (for s = 0),

the frog's plateau and its first day (clock about 0.7 per day) and the rat's three days (0.7 to 0.8 per day; 1.36 per day from protein) are of one
size. This was chosen after seeing these numbers, so they are no evidence for it.

What it would cost: the way in now draws on the store during a famine. Keeping it large eats the store; letting it shrink costs time later.

## 5. Data for a later test (not opened)

- Japanese quail, gizzard, fibre raised and lowered in three successive trials (Starck 1999, J. Exp. Biol. 202, 3171): numbers not read. Shape unknown (behind the journal's page).
- Red knots, gizzard by ultrasound, hard and soft food in turn, groups of 9, 10 and 11 birds (Dekinga et al. 2001, J. Exp. Biol. 204, 2167): end values seen in the abstract, days between not read.
- Fair test: set the clock and the floor on the loss, then foretell the whole return with no further number. Rival: a straight line, and one clock for each direction.
- Both are gizzards, worked by grinding (PW1 side), not guts. No card before the shape is known.

## 6. Which data could decide (added the same day, after PW3)

What decides is the return against the loss: C_KEPT_PATHS closes the last gap slower than the loss clock for a way in (p > 0) and faster for a
carrying path (p < 0). The simplest rival is one clock for both ways (p = 0). Digits in abstracts, results and captions were masked while reading.

| Data | Shape | Access | Can it decide? |
|---|---|---|---|
| Quail gizzard, Starck 1999 | not known | paper for sale, no open copy | not used |
| Red knot gizzard, Dekinga et al. 2001 | birds measured again and again by ultrasound; days not known; end values seen in the abstract | open copy at the University of Groningen, behind a check for robots that we do not pass by machine | side: yes at 5 % error (dchi2 10 to 16); against p = 0: only just (4 to 7); no at 10 % |
| Locust midgut, PMC13859468 | loss 12, 24, 36 h; return at 48, 60, 72, 84 h; 9 to 10 insects a point, growing controls | open, CC BY | no: dchi2 5 against the other side and 1 against p = 0 at 5 % error; 2 and 0.6 at 10 % |
| Rat leg muscles, adult and old, PMC4761718 | one point of loss (14 d), return at 1, 3, 7, 14 d; 6 to 7 rats a point; five muscles | open, CC BY | no: one point of loss does not give the clock |
| Mouse leg muscles in a cast, PMC5788772 | loss at one time, return at 1 and 14 d | open, CC BY-NC-ND | no, same reason |

Forecast: 60 made-up data sets for each case, full size 1, true values p = 0.5, k = 1.4 per day, m = 0.5 (locust) and p = -1, k = 0.25 per
day, m = 0.4 (gizzard, days guessed). Sandbox, not kept as code.
No card is drafted: the days and the error of the knot data must be known first.

Later the same day: the author saved the knot paper. Shape: seven phases (three down, four up), group means every second day by an observer blind to
group, days since the switch in a figure, no table by day. A new forecast on this design (T061 script) is good enough for a draft card, which
waits for the author. The figure has not been opened.

T061 was run once the same day: FAILED. A straight change that stops describes the gizzards better than the law of kept paths.
