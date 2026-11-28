# Publicar o ACNL-Recomp no GitHub

Esta pasta é o **repositório de código**. Ela **não contém** ROM, assets, saves
ou caminhos pessoais. Os arquivos da release são gerados pelos scripts em
`build\` (veja `docs\COMO-COMPILAR.md`).

## Arquivos da release

| Arquivo | Para que serve |
| :--- | :--- |
| `ACNL-Setup-3.0.2.exe` | Instalador (recomendado para a maioria dos usuários) — `build\build-installer.ps1` |
| `ACNL-Portable-3.0.2.zip` | Versão portátil, sem instalador — `build\build-portable.ps1` |
| `ACNL-Installer-v3.0.2.zip` | O instalador + documentação, em ZIP |
| `3dsrecomp.exe` | Recompilador usado pelo bootstrap quando falta |
| `SHA256SUMS.txt` | Hashes para verificar os downloads |
| `README.md` | Texto principal do repositório |
| `docs\LEIA-ME.txt` | Instruções para o usuário final |
| `THIRD-PARTY-NOTICES.txt` | Créditos e licenças de terceiros |
| `LICENSE` | Licença MIT do projeto |

---

## 1. Criar o repositório

1. Acesse <https://github.com/new>.
2. Nome sugerido: `ACNL-Recomp`.
3. Visibilidade: **Public**.
4. Descrição sugerida:
   > Launcher e instalador para PC do ACNL-Recomp — recompilação estática de Animal Crossing: New Leaf. Sem ROM ou assets.
5. Envie todo o conteúdo de `ACNL-Recomp-Source` (código, docs e scripts de
   build) para o repositório.
   - **Não** envie ROM, `game-data\`, `output\`, `zakuro\`, `tools\` nem
     `installer\3dsrecomp.exe` (o `.gitignore` já bloqueia esses itens). O
     binário vai como **asset da release**, não no git.

> Dica: o `README.md` já contém o aviso legal e as instruções. Se quiser, adicione uma captura de tela do launcher no topo.

---

## 2. Criar a release `v3.0.2`

1. No repositório, abra **Releases** → **Draft a new release**.
2. **Choose a tag**: `v3.0.2` → **Create new tag on publish**.
3. **Target**: `main`.
4. **Release title**: `ACNL-Recomp v3.0.2`.
5. Anexe os arquivos:
   - `ACNL-Setup-3.0.2.exe`
   - `ACNL-Portable-3.0.2.zip`
   - `ACNL-Installer-v3.0.2.zip`
   - `3dsrecomp.exe`
   - `SHA256SUMS.txt`
6. Marque como **Latest release** e publique. As releases `v3.0.1`, `v3.0` e
   `v2.0` continuam disponíveis em `/releases/tag/v3.0.1`,
   `/releases/tag/v3.0` e `/releases/tag/v2.0` — não apague nem substitua os
   arquivos antigos.

---

## 3. Texto sugerido para a release

```markdown
## ACNL-Recomp v3.0.2

Instalador e launcher para PC do ACNL-Recomp, a recompilação estática de
Animal Crossing: New Leaf (Nintendo 3DS) para x86_64.

### O que o instalador faz
- Instala o launcher PySide6/Qt e o bootstrap.
- Baixa automaticamente o runtime Zakuro e o compilador w64devkit (GCC).
- Verifica os downloads por SHA256, com até 3 tentativas e exibição de velocidade/ETA.
- Abre o launcher ao terminar.
- O `3dsrecomp.exe` vem dentro do pacote e também é baixado pelo bootstrap se
  faltar, com verificação por SHA256.

### Novidades
- Correção: o `3dsrecomp` agora é baixado automaticamente e não bloqueia mais a
  abertura do launcher se o download falhar.
- Launcher reescrito em PySide6/Qt, com nova identidade visual "folha modernizada".
- Interface com 5 abas: Jogar, Gráficos, Controles, Estatísticas e Sobre.
- Saudações automáticas com o usuário do PC e o período do dia, sem repetir a anterior.
- Discord Rich Presence enquanto o jogo está rodando: nome, ROM e tempo de sessão.
- Novo ícone multi-resolução (16–256) e compatibilidade com `launcher_config.json`
  e `settings.toml`.
- Versão portátil atualizada com `portable.flag`.

### Como usar
1. Baixe `ACNL-Setup-3.0.2.exe` e execute.
2. Selecione a sua própria ROM (`.3ds` ou `.cxi`).
3. Clique em Recompilar e depois em JOGAR.

### Aviso legal
Este projeto não contém e não distribui ROM, assets ou qualquer material
protegido por direitos autorais da Nintendo. É necessário possuir uma cópia
legítima do jogo e gerar o seu próprio dump.

### Verificação
Confira os hashes em `SHA256SUMS.txt`.
```

---

## 4. Checklist antes de publicar

- [ ] Testar o instalador em uma **VM ou PC limpo** (sem MSYS2/GCC instalado).
- [ ] Confirmar que `ACNL-Setup-3.0.2.exe` instala, abre o launcher e desinstala.
- [ ] Confirmar que a desinstalação preserva `game-data\`, `output\` e `launcher_config.json`.
- [ ] Testar a versão portátil (`INICIAR.cmd`) em uma pasta nova.
- [ ] Conferir os hashes de `SHA256SUMS.txt`.
- [ ] Confirmar que nenhum arquivo da release contém ROM, assets, saves ou caminhos pessoais.
- [ ] Revisar o aviso legal no `README.md` e no `LEIA-ME.txt`.
- [ ] (Opcional) Assinar o executável para reduzir o aviso do SmartScreen.
- [ ] (Opcional) Criar um workflow de GitHub Actions para gerar o instalador a cada tag.

---

## 5. Verificar os hashes (Windows)

No PowerShell, dentro da pasta dos arquivos baixados:

```powershell
Get-FileHash .\ACNL-Setup-3.0.2.exe -Algorithm SHA256
Get-FileHash .\ACNL-Portable-3.0.2.zip -Algorithm SHA256
Get-FileHash .\ACNL-Installer-v3.0.2.zip -Algorithm SHA256
```

Compare com o conteúdo de `SHA256SUMS.txt`.

---

## 6. Observações

- **SmartScreen:** como o executável não tem assinatura de código, o Windows pode exibir um aviso na primeira execução. Isso é esperado; a assinatura exige um certificado (geralmente pago).
- **Atualizações de dependências:** o bootstrap consulta a API do GitHub para pegar a versão mais recente do Zakuro e do w64devkit. Se a API falhar, usa URLs e hashes fixos de fallback.
- **ROM:** nunca anexe ROM, assets, saves ou a pasta `game-data\` na release.
