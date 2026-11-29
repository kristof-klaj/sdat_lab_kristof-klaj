# Copilot-napló

A GitHub Copilot (VS Code) használatát itt dokumentálom: mit kértem tőle, és mit válaszolt.

A Copilot által generált kódot változtatás nélkül, külön commitba teszem `(Copilot)` jelöléssel,
a saját módosításaimat a következő commitba `(saját javítás)` jelöléssel.
Így a commitok diffje mutatja, mit írt a Copilot és mit módosítottam rajta én.

---
## 1. – 2026-11-28 – Stage 1 / 1.3: tesztek unittest formára

**Prompt:**
>Írd át a stage_one/tests/test_quiz.py-t unittest.TestCase osztályokba, hogy unittesttel és pytesttel is fusson. A parametrize helyett subTest-et használj. A tesztek tartalmát és nevét ne változtasd, új tesztet ne írj, a quiz.py-hoz ne nyúlj.

**Copilot válasza:**
>A `test_quiz.py` tesztjeit unittest.TestCase osztályokba rendeztem, a paraméterezett eseteket subTest-ek váltják ki. A tesztnevek és tartalmuk megmaradtak; a quiz.py-hoz és más fájlokhoz nem nyúltam. Ellenőrzés: unittesttel 5 teszt, pytesttel 5 teszt és 3 subtest sikeres.

**Commit:** 
„Stage 1 REFACTOR (Copilot): convert tests to unittest.TestCase” (5f048201ad27ab2c0558ae07bd1f012fdc38e719)

---
## 2. – 2026-11-29 – Stage 1 / 2.1: is_correct_answer esetek bővítése

**Prompt:**
>A stage_one/tests/test_quiz.py TestAnswerValidation osztályában bővítsd az is_correct_answer tesztjeit. Ez a függvény csak True/False-t ad vissza, ezért itt csak ezt ellenőrizd, szöveges visszajelzést ne.
>test_correct_answer_ignores_case_and_surrounding_spaces: a helyes betű nagy- és kisbetűvel, szóköz nélkül / előtte / utána / mindkét oldalon (8 eset), mind a négy címkével (A–D). Ha a QUIZ_PROJECT.md alapján további elfogadandó esetet látsz, csak sorold fel, ne írd bele.
>test_empty_or_invalid_answer_is_incorrect: ezekre az esetekre False: üres szöveg (mint ami már benne van a kódban), csak szóköz vagy más whitespace (például tabulátor), betű, ami nem A–D (nagy- és kisbetűvel is, szóközzel is), számjegy, írásjel vagy speciális karakter, több karakter (például két betű, vagy egy betű írásjellel: "B.", "B)", "AB").
>Új teszt: ha a helyes válasz "B", akkor egy másik érvényes címke (kis- és nagybetűvel, szóközzel is) False.
>subTest-et használj. Csak ezt az osztályt módosítsd, a quiz.py-hoz és más fájlhoz ne nyúlj, git parancsot ne futtass.
>A válaszod végén sorold fel, milyen eseteket írtál be.

**Copilot válasza:**
>A test_quiz.py fájlban csak a TestAnswerValidation tesztjeit bővítettem. Mindhárom teszt sikeres: Ran 3 tests ... OK.
>
>Beírt esetek:
>
>Helyes válasz mind a négy címkére (A–D), nagy- és kisbetűvel, szóköz nélkül, előtte, utána vagy mindkét oldalon.
>Hibás válasz: üres szöveg, szóköz, tabulátor, sortörés; E/e szóközzel is; számjegy; írásjel/speciális karakter (!, @); több karakter (B., B), AB).
>Ha a helyes válasz B, más érvényes címkék (A, C) kis- és nagybetűvel, szóközváltozatokkal.
>A QUIZ_PROJECT.md nem ír elő további, a kért eseteken felüli elfogadandó esetet.

**Commit:** 
„Stage 1 TESTS (Copilot): extend is_correct_answer cases” (659c6c5b8ed1d10eb688c1e6f4e8bc025395224e)
