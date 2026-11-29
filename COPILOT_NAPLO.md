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

---
## 3. – 2026-11-29 – Eszköz: tdd.sh naplózó szkript

**Prompt:**
>Készíts a repó gyökerébe egy tdd.sh bash szkriptet. A stage mappából fogom futtatni így: ../tdd.sh "[RED] 2.2 leírás".
>
>Ha nincs argumentum, írja ki, hogyan kell használni, és lépjen ki.
>Ellenőrizze, hogy az aktuális mappában van-e tests mappa. Ha nincs, írjon hibaüzenetet és lépjen ki.
>A ./tdd_log.txt végére fűzzön egy üres sort, majd egy fejlécet: ===== <szöveg> — <ÉÉÉÉ-HH-NN ÓÓ:PP> =====.
>Futtassa a python -m unittest -v-t, majd a python -m pytest -v tests-et. Mindkettő elé kerüljön egy --- unittest:, illetve --- pytest: címke. A kimenet (stdout és stderr) jelenjen meg a képernyőn, és kerüljön a naplóba is.
>Akkor is fusson le mindkét futtató, ha a tesztek elbuknak (a RED fázisban ez a cél).
>Git parancsot ne futtass, és más fájlhoz ne nyúlj.

**Copilot válasza:**
>Létrehoztam a tdd.sh szkriptet a projekt gyökerében. Ellenőrzi a tests mappát, fejlécet és címkézett futási kimeneteket fűz a ./tdd_log.txt-hez, és az első futás sikertelensége esetén is elindítja a másodikat.
>
>A Bash-szintaxis ellenőrzése sikeres volt. Nem futtattam a teszteket, így a naplófájlt nem módosítottam.

**Commit:** 
„Tooling (Copilot): add tdd.sh test logging script” (8911d03b595d9d6257b97e07a7ef1c2cbd335b93)

---
## 4. – 2026-11-29 – Stage 1 / 2.2: TestQuestionData hozzáadása

**Prompt:**
>A stage_one/tests/test_quiz.py-ban hozz létre egy új TestQuestionData osztályt (unittest.TestCase), amely a QUESTIONS adatait ellenőrzi:
>
>legalább 5 kérdés van;
>minden kérdés szövege nem üres és nem csak whitespace;
>minden kérdésnek pontosan az "A", "B", "C", "D" kulcsú opciói vannak;
>minden opció szövege nem üres;
>a correct_answer az "A", "B", "C", "D" egyike (nagybetűvel);
>nincs két egyforma kérdés, és egy kérdésen belül nincs két egyforma opció.
>Kérdésenként subTest-et használj. Csak ezt az új osztályt írd meg, a quiz.py-hoz és más fájlhoz ne nyúlj, git parancsot ne futtass. A válaszod végén sorold fel, milyen teszteket írtál. Ha van még valamilyen javaslatod a QUIZ_PROJECT.md alapján, mondd.

**Copilot válasza:**
>A test_quiz.py fájlban létrehoztam a TestQuestionData osztályt. Az új osztály mind a 7 tesztje sikeres.
>
>Írt tesztek:
>
>Legalább öt kérdés van.
>A kérdésszöveg nem üres és nem csak whitespace.
>Az opciók kulcsai pontosan A, B, C, D.
>Minden opció szövege nem üres.
>A correct_answer nagybetűs A–D címke.
>Nincsenek ismétlődő kérdésszövegek.
>Egy kérdésen belül nincsenek ismétlődő opciószövegek.
>Javaslat a QUIZ_PROJECT.md alapján: a tesztek szerkezetileg ellenőrzik a correct_answer címkét, de azt nem, hogy a megjelölt opció tartalmilag valóban helyes-e, illetve hogy csak egy opció helyes. Ezt külön, elvárt válaszokat rögzítő teszttel lehetne ellenőrizni.

**Commit:** 
„Stage 1 TESTS (Copilot): add question data tests” (73d3d5195ff000f49ef7881ffebaa519da278491)
