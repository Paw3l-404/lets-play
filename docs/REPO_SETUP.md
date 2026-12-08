# Jak stworzyć profesjonalne repo dla Let's Play

Ten dokument to checklista krok po kroku (Windows).

## 1. Zainstaluj Git (jeśli nie działa w terminalu)

1. Pobierz: https://git-scm.com/download/win
2. Instaluj z domyślnymi opcjami (ważne: **Git from the command line**)
3. Zamknij i otwórz ponownie terminal / Cursor
4. Sprawdź:

```powershell
git --version
```

## 2. Skonfiguruj Git (raz na komputer)

```powershell
git config --global user.name "Twoje Imię"
git config --global user.email "twoj@email.com"
```

Email najlepiej ten sam co na GitHub.

Opcjonalnie (wygodne na Windows):

```powershell
git config --global init.defaultBranch main
git config --global core.autocrlf true
```

## 3. Załóż repo na GitHub

1. Wejdź na https://github.com/new
2. Ustawienia:
   - **Repository name:** `lets-play`
   - **Description:** `Map-based app to find people for sports and activities across Poland`
   - **Public** (lepiej pod CV)
   - **NIE** zaznaczaj „Add a README” (mamy już lokalny)
   - **NIE** dodawaj `.gitignore` ani license przez GitHub (już są w projekcie)
3. Create repository

## 4. Podłącz lokalny projekt do GitHub

W PowerShell:

```powershell
cd C:\Users\Paweł\lets-play

git init -b main
git add .
git status
git commit -m "Initial commit: project bootstrap and README"

git remote add origin https://github.com/TWOJ_NICK/lets-play.git
git push -u origin main
```

Jeśli GitHub pokazuje SSH zamiast HTTPS i masz klucze SSH:

```powershell
git remote add origin git@github.com:TWOJ_NICK/lets-play.git
git push -u origin main
```

## 5. Ustawienia profesjonalnego repo na GitHub

Wejdź w **Settings** repozytorium i ustaw:

### General
- Description + topics: `fastapi`, `python`, `leaflet`, `maps`, `sports`, `portfolio`
- Website (później, po deployu)

### Branches
- Branch protection dla `main` (opcjonalnie na start):
  - Require pull request before merging (gdy pracujesz solo, możesz pominąć na początku)

### Security
- Enable **Dependabot alerts** (gdy pojawią się dependency files)

### About (prawa kolumna na stronie repo)
- Dodaj topics
- Przypnij README jako widoczne

## 6. Dobre praktyki od pierwszego commita

Trzymaj w repo:
- `README.md` — co to jest, jak uruchomić, stack
- `.gitignore` — bez `.env`, venv, sekretów
- `LICENSE` — MIT jest OK na portfolio
- `docs/` — brief / decyzje produktowe

Nigdy nie commituj:
- haseł, API keys
- pliku `.env`
- bazy lokalnej / uploadów użytkowników

Struktura branchy (prosto):
- `main` — stabilna wersja
- `feature/...` — nowe rzeczy
- `fix/...` — poprawki

## 7. Co wypada mieć zanim pokażesz repo w CV

- czytelny README po angielsku
- działający deploy + link w README
- screenshots / GIF mapy w README (później folder `docs/images`)
- krótkie „Features” i „Tech stack”
- issue’y albo milestone MVP (opcjonalnie, wygląda dojrzale)

## 8. Szybki test, że wszystko jest OK

Po `git push`:
1. Odśwież stronę repo na GitHub
2. Widzisz README, LICENSE, `.gitignore`, `docs/`
3. Branch nazywa się `main`
4. Commit message jest sensowny
