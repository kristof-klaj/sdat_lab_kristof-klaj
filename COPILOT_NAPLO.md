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
Stage 1 REFACTOR (Copilot): convert tests to unittest.TestCase” (5f048201ad27ab2c0558ae07bd1f012fdc38e719)
