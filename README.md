 <div align="center">

<img src="https://img.shields.io/badge/%E2%97%88-SENTINEL-8B5CF6?style=for-the-badge&labelColor=111827" alt="SENTINEL"/>

### `◈` Coletor modular para Windows

**100% Python stdlib · Zero dependências externas**

<p>
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?style=flat-square&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/Windows-Suportado-0078D4?style=flat-square&logo=windows&logoColor=white"/>
  <img src="https://img.shields.io/badge/Dependências-Zero-22C55E?style=flat-square"/>
  <img src="https://img.shields.io/badge/Licença-MIT-8B5CF6?style=flat-square"/>
</p>

<p>
  <img src="https://img.shields.io/badge/Navegadores-6366F1?style=flat-square"/>
  <img src="https://img.shields.io/badge/Wallets-6366F1?style=flat-square"/>
  <img src="https://img.shields.io/badge/Processos-6366F1?style=flat-square"/>
  <img src="https://img.shields.io/badge/Áudio-6366F1?style=flat-square"/>
  <img src="https://img.shields.io/badge/Rede-6366F1?style=flat-square"/>
  <img src="https://img.shields.io/badge/Arquivos-6366F1?style=flat-square"/>
</p>

<br/>

<img src="docs/painel.png" width="850" alt="Painel SENTINEL"/>

<br/>

*Observe. Analise. Compreenda.*

</div>

---

## ◈ Sobre

O **SENTINEL** é um projeto modular em Python voltado à análise e ao reconhecimento de sistemas Windows.

Possui interface gráfica, módulos independentes, geração de relatórios HTML e exportação de resultados em ZIP.

## ⬡ Funcionalidades

| Módulo | Descrição |
|:--|:--|
| 🌐 **Navegadores** | Inspeção de metadados e configurações |
| ◈ **Wallets** | Inventário de carteiras instaladas |
| 💻 **Sistema** | Informações de hardware e sistema operacional |
| ⚙️ **Processos** | Enumeração de processos ativos |
| 📡 **Rede** | Diagnósticos de rede e Wi-Fi |
| 📁 **Arquivos** | Inventário de documentos |
| 📸 **Screenshot** | Captura de tela para diagnóstico autorizado |
| 📊 **Relatórios** | Dashboard HTML e exportação ZIP |
| 🖥️ **Interface** | Painel gráfico com logs em tempo real |

## ⚡ Início rápido

Clone o repositório e entre no diretório:

```bash
git clone https://github.com/SEU_USUARIO/infostealer.git
cd infostealer
```

**Com interface gráfica:**

```bash
python run.py --gui
```

**Sem interface gráfica:**

```bash
python run.py
```

## ⚙️ Configuração

As configurações ficam em `src/config.py`, com possibilidade de sobrescrita por `config.local.json`.

| Configuração | Descrição |
|:--|:--|
| `report` | Geração de relatório HTML |
| `max_file_mb` | Limite individual de arquivo |
| `max_total_mb` | Limite total de saída |
| `single_instance` | Evita execuções duplicadas |
| `channels` | Configuração de canais de saída |

## 📦 Build

```bash
pip install pyinstaller
build.bat
```

O workflow `.github/workflows/build.yml` automatiza a compilação para Windows.

---

## 🗺️ Roadmap

Ideias organizadas por prioridade. Nada aqui representa uma promessa de prazo — é uma fila de trabalho.

**Legenda:** ` [ ] ` Aberto · ` [~] ` Em andamento · ` [x] ` Concluído

### v1.1 — Robustez

- [~] Melhorias de compatibilidade com versões recentes do Chrome e Edge.
- [~] Correção de caracteres especiais e dead keys na interface.
- [~] Aprimoramento do gerenciamento de logs.
- [~] Armazenamento local resiliente durante falhas de rede.
- [~] Retry com backoff exponencial para operações de rede.
- [~] Criptografia robusta para arquivos exportados.
- [~] Seletor de dispositivos de áudio para diagnósticos autorizados.
- [~] Inventário de downloads do navegador.

### v1.2 — Cobertura

- [ ] Compatibilidade com navegadores Chromium adicionais.
- [ ] Ampliação do inventário de aplicações e extensões.
- [ ] Inventário de softwares instalados e serviços Windows.
- [ ] Diagnósticos de adaptadores, DNS e compartilhamentos de rede.
- [ ] Auditoria de variáveis de ambiente e configurações SSH.

### v1.3 — Entrega

- [ ] Melhorias na confiabilidade das operações de comunicação.
- [ ] Suporte a proxy HTTP/HTTPS.
- [ ] Assinatura digital dos binários no CI.
- [ ] Instalador MSI com desinstalador.
- [ ] Sistema de atualização baseado em Releases.

### v2 — Arquitetura

- [ ] Abstração multiplataforma: Linux e macOS.
- [ ] Módulos plugáveis por entry point.
- [ ] Painel web local como alternativa ao Tkinter.
- [ ] Criptografia de arquivos com chave individual.
- [ ] Telemetria de execução: duração, falhas e volume.

### Fora de escopo

- Bypass ativo de EDR, packers e ofuscação pesada. O objetivo é manter o código legível.
- Operações que dependam de privilégios elevados para contornar controles de segurança.
- Android e iOS.

---

## 📄 Licença

Distribuído sob a licença MIT.

---

<div align="center">

<img src="https://img.shields.io/badge/◈_SENTINEL-111827?style=for-the-badge" alt="SENTINEL"/>

**Observe. Analise. Compreenda.**

<sub>Desenvolvido em Python · Windows</sub>

</div>
