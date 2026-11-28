# Como compilar

Passo a passo para gerar o launcher, o instalador e a versão portátil a partir
do código-fonte.

---

## 1. Requisitos

| Item | Observação |
| :--- | :--- |
| Windows 10/11 64 bits | Alvo do Zakuro e do 3dsrecomp é x86_64 |
| Python 3.10+ | Roda o launcher em desenvolvimento e o PyInstaller |
| Windows PowerShell 5.1 | Já vem no Windows (`powershell.exe`) |
| [ps2exe](https://github.com/MScholtes/PS2EXE) | Compila o bootstrap `.ps1` em `.exe` |
| [Inno Setup 6/7](https://jrsoftware.org/isinfo.php) | Gera o `ACNL-Setup-3.0.2.exe` |
| `3dsrecomp.exe` | Recompilador (MIT). Não é redistribuído aqui (opcional no build) |

Instale as dependências uma vez:

```powershell
python -m pip install -r launcher_py\requirements.txt
Install-Module ps2exe -Scope CurrentUser
```

### Sobre o `3dsrecomp.exe`

O repositório oficial <https://github.com/fearkov/3dsrecomp> não publica binário
pronto. O projeto disponibiliza o executável como asset `3dsrecomp.exe` na
release `v3.0.2`. Opções:

- **Baixar da release:** baixe `3dsrecomp.exe` e coloque em
  `installer\3dsrecomp.exe` para gerar pacotes já com o recompilador.
- **Compilar:** `cargo build --release` no repositório do 3dsrecomp e copiar
  `target\release\3dsrecomp.exe`.

Durante a instalação, o bootstrap baixa o asset automaticamente se o binário
estiver faltando, sempre conferindo o SHA256.

---

## 2. Compilar o launcher e o bootstrap

```powershell
powershell -ExecutionPolicy Bypass -File build\build-launcher.ps1
```

Saída em `installer\`:

- `ACNL-Launcher.exe`
- `ACNL-Bootstrap.exe`

O script usa `ps2exe` com as flags `-x64 -STA -noConsole -DPIAware -supportOS
-noConfigFile` e garante que os `.ps1` fiquem em UTF-8 com BOM (necessário para
os acentos no Windows PowerShell).

---

## 3. Gerar o instalador

```powershell
powershell -ExecutionPolicy Bypass -File build\build-installer.ps1
```

Saída: `installer\output\ACNL-Setup-3.0.2.exe`.

Se o Inno Setup estiver em outro lugar:

```powershell
powershell -ExecutionPolicy Bypass -File build\build-installer.ps1 -Iscc "C:\caminho\ISCC.exe"
```

---

## 4. Gerar a versão portátil (opcional)

```powershell
powershell -ExecutionPolicy Bypass -File build\build-portable.ps1
```

Saída:

- `dist\ACNL-Portable-3.0.2\` — pasta pronta para usar
- `dist\ACNL-Portable-3.0.2.zip`

---

## 5. Testar sem compilar

O launcher roda direto como script, o que ajuda a depurar a interface:

```powershell
python launcher_py\src\main.py
```

Para o launcher encontrar o projeto, ele deve estar na mesma pasta de
`zakuro\zakuro.exe` (ou selecione a pasta quando ele pedir).

---

## Estrutura gerada

```
installer\
  ACNL-Launcher.exe        (build)
  ACNL-Bootstrap.exe       (build)
  3dsrecomp.exe            (você fornece)
  leaf.ico
  installer.iss
  output\
    ACNL-Setup-3.0.2.exe     (build)
dist\
  ACNL-Portable-3.0.2\
  ACNL-Portable-3.0.2.zip
```

---

## Problemas comuns

- **`Import-Module ps2exe` falha:** instale com
  `Install-Module ps2exe -Scope CurrentUser` e confirme com
  `Get-Module ps2exe -ListAvailable`.
- **Acentos quebrados no `.exe`:** os `.ps1` precisam de BOM UTF-8; o
  `build-launcher.ps1` já cuida disso.
- **`ISCC.exe nao encontrado`:** instale o Inno Setup 6/7 ou use `-Iscc`.
- **Instalador não compila por falta de arquivo:** rode
  `build\build-launcher.ps1` antes. Sem `installer\3dsrecomp.exe` o pacote é
  gerado sem o binário, mas o bootstrap baixa o asset na instalação.
