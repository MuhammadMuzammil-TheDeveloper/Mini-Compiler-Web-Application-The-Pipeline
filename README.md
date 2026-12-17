# Mini Compiler Web Application — Assignment 1

## Project structure
- `app.py` — Flask controller and routes
- `compiler_core.py` — tokenizer, symbol table, recursive-descent parser
- `templates/index.html` — web interface
- `requirements.txt` — dependencies

## Run on Windows (PowerShell)
```powershell
cd path\to\mini_compiler_assignment1
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```
Open `http://127.0.0.1:5000` in your browser.

## Required demo tests
1. `int total = price + 100;`
2. `float y = x + 3.5 * 2;`
3. `int pay = salary @ 2;`
4. `int x = ;`
5. `int a = 5; int a = 6;`

## Important
This is a standalone implementation based on the assignment brief. The assignment says to reuse your Labs 2–5 code and the instructor's accompanying starter guide. Those materials were not included with the uploaded question paper, so compare `compiler_core.py` with your actual lab implementations and starter guide before submission. The grammar currently supports declarations of the form:
`type identifier = arithmetic_expression ;`
Multiple declarations are accepted. Identifiers in expressions are tokenized but are not required to have prior declarations.

## Submission
Create the required screenshots on your own running browser so the browser URL bar is visible:
- successful compile
- lexical error
- duplicate declaration

Then save them as `screenshots.pdf`. Do not submit this README if your instructor requires only the three named source files.
