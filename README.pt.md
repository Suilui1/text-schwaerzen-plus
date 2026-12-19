# Text schwärzen Plus

**Repositório oficial.** Este é o repositório original de Text schwärzen Plus, de Suilui1.
A versão mais recente é [v2.10.105 (17 de dezembro de 2026)](https://github.com/Suilui1/text-schwaerzen-plus/releases/latest).
Outras cópias ou forks podem ser mais antigos.

[English](README.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Italiano](README.it.md) · Português · [日本語](README.ja.md) · [中文](README.zh.md)

Tarja o **texto** em imagens, PDFs e arquivos de texto — no Windows, Linux, macOS e Android.
Tudo acontece no aparelho: sem rede, sem conta, nada é enviado.
O nome diz o que faz: o que é tarjado é o *texto* na imagem, não a imagem.

![Text schwärzen Plus](notizen/bilder/social-preview-1280x640.png)

## Baixar

| Sistema | Arquivo |
|---|---|
| Windows | `Text-schwaerzen-Plus-windows-setup.exe` (instalador: menu Iniciar, atalho, desinstalação) ou `.zip` sem instalação |
| macOS | `.pkg` (instala «Text schwärzen Plus.app»), `.dmg` ou `-macos-rechner.zip` |
| Linux | `.deb`, `.tar.gz` ou `-linux-installer.tar.gz` (usa o Python do sistema) |
| Android | `.apk` — não está na Play Store; o aparelho pede permissão uma vez |

**Todas as versões:** https://github.com/Suilui1/text-schwaerzen-plus/releases/latest — cada arquivo nasce de um único caminho de compilação para os quatro sistemas.

## O que ele sabe fazer

- **Dirigido automaticamente:** endereços, telefones, IBAN, chaves, cabeçalhos, saudações, nomes, códigos e números de cliente
- **Tudo:** cada linha de texto reconhecida
- **Escolha de palavras:** as palavras reconhecidas como lista com caixas; as marcadas são tarjadas — no lugar exato na imagem, página por página no PDF
- **Lotes:** vários arquivos numa passada — uma intensidade para todos, progresso arquivo por arquivo
- **Conferir:** depois de tarjar, «O texto realmente sumiu?» indica se ainda há texto legível
- **Pré-visualização:** antes de tarjar, ver que tipos as regras atingem — números de telefone, números fiscais e identificadores de IVA alemães incluídos
- **Janela inicial:** imagem, PDF e texto em três cartões; «Editados recentemente» abre o arquivo no aplicativo
- **Informações:** dois links — código-fonte no GitHub e julius-k.de
- **Marcar à mão:** retângulo, realce, sublinhado, tachado, linha, seta, elipse, texto, carimbo, desfoque — cor e espessura escolhidas, objetos movíveis e giratórios por uma alça
- **Buscar no PDF:** encontra uma palavra em **todas** as páginas e tarja cada ocorrência
- **PDF pesquisável (opcional):** acrescenta uma camada de texto invisível — o PDF tarjado continua pesquisável, mas o texto tarjado não volta
- **Ver e buscar arquivos de texto:** janela própria, ocorrências marcadas e contadas
- **Oito idiomas** na interface (de, en, fr, es, it, pt, ja, zh)
- **Depois de salvar:** o resultado fica ao lado do original — com **Abrir resultado** e um lembrete para conferir

## Comparação com alternativas conhecidas

| Critério | Text schwärzen Plus | Apple Preview | Acrobat Pro | Editores de imagem / online |
|---|---|---|---|---|
| Preço e licença | grátis, MIT | grátis (macOS) | € 23,99/mês | em geral grátis |
| Reconhecimento automático | OCR e regras: IBANs, endereços, telefones, códigos | nenhum (só manual) | busca e tarja por padrões | nenhum (só manual) |
| PDFs e fotos inteiros | sim, com lista de palavras para marcar | só manual, página por página | sim, com OCR | sem reconhecimento de texto |
| Arquivos de texto simples (.txt) | sim, visualizador próprio | não | não | não |
| Segurança (PDF) | alta: as páginas viram imagens, o texto não pode mais ser copiado | alta, mas só com a ferramenta Redigir | alta: a camada de texto é removida | baixa: o texto coberto costuma ficar embaixo |
| Plataformas | Windows, Linux, macOS, Android | só macOS | Windows, macOS | depende da ferramenta |

O que ele faz melhor: encontra palavras com OCR e as oferece numa lista para marcar, tarja um termo de busca no PDF inteiro e funciona em quatro sistemas — sem assinatura, sem conta e sem rede. Onde os outros estão à frente: o Preview e o Acrobat apagam apenas os trechos tarjados — o texto restante continua texto de verdade e é pesquisável sem erros de reconhecimento. Aqui cada página vira uma imagem; por opção, o aplicativo acrescenta uma camada de texto invisível a partir do reconhecimento, e o PDF continua pesquisável, mas a camada pode conter erros de reconhecimento. E sem uma conta paga de desenvolvedor da Apple, o macOS avisa na primeira abertura.

## Por que é seguro com PDF

Pintar retângulos sobre o texto parece bom, mas o texto continua embaixo e pode ser selecionado e copiado. Este aplicativo reescreve cada página como imagem. O resultado não é mais pesquisável por padrão — esse é o preço da segurança, e é intencional. Se desejar, o aplicativo acrescenta uma camada de texto invisível a partir do reconhecimento; o PDF continua pesquisável, sem que o texto tarjado volte.

## Limites, ditos abertamente

- Sempre é preciso olhar o resultado: nomes sem endereço ou número não são reconhecidos com segurança.
- A versão Android ainda não tem todas as ferramentas da versão de computador.
- O Android funciona apenas em dispositivos de 64 bits (arm64); dispositivos de 32 bits não são mais aceitos.
- A versão macOS não é assinada nem notarizada (sem conta de desenvolvedor) — clique direito → Abrir na primeira vez.
- O PDF pesquisável depende do reconhecimento de texto; o PDF de imagem seguro continua sendo o padrão.

## Compilar e testar

```
pip install pillow pymupdf pytesseract
# mais Tesseract com o arquivo de idioma alemão (deu.traineddata)
```
Os pacotes Windows e Linux trazem o Tesseract; não há nada a instalar.
Um único caminho de compilação para os quatro sistemas: `.github/workflows/bauen.yml`.

## Como foi testado

Cada verificação se nomeia e falha em voz alta — nenhuma apenas imprime.
- Computador (macOS, Windows 10, Ubuntu 26.04): doze séries verdes — cada botão, cada diálogo, busca em PDF por todas as páginas, visualizador de texto com busca, oito idiomas, rotação a 100/25/8/7 %, conjuntos de cores, resultados idênticos byte a byte e pixel a pixel.
- Android: 14 testes instrumentados (UIAutomator) num Galaxy S10 (Android 16) e num emulador — todos verdes.

## Estrutura

| Arquivo | Finalidade |
|---|---|
| `textschwaerzen/erkennung.py` | reconhecimento de texto com Tesseract, palavra por palavra com posição |
| `textschwaerzen/regeln.py` | o que é tarjado (endereços, nomes, códigos …) |
| `textschwaerzen/masken.py` | preencher os retângulos |
| `textschwaerzen/pdf.py` | rasterizar páginas de PDF e reescrevê-las |
| `textschwaerzen/gui.py` | janelas: escolha, lista de palavras, moldura, progresso, visualização de texto |
| `textschwaerzen/editor.py` | editor de marcação: ferramentas, zoom, rotação, busca |
| `textschwaerzen/markieren.py` | as marcas e como chegam à imagem |
| `textschwaerzen/textdatei.py` | tarjar arquivos de texto linha por linha |
| `android/` | versão Android (Kotlin) |
| `.github/workflows/bauen.yml` | o único caminho de compilação para os quatro sistemas |

## Linha de comando (para conferir)

```
python -m textschwaerzen --bild foto.png --modus gezielt
python -m textschwaerzen --pdf contrato.pdf --modus alles
python -m textschwaerzen --text anotacoes.txt --modus alles
```

O resultado fica ao lado do original e se chama `<name>-bearbeitet.<ext>`
(interface em alemão; interface em inglês: `<name>-edited.<ext>`).

## Código e licença

Código: https://github.com/Suilui1/text-schwaerzen-plus · Licença: veja [LICENSE](LICENSE) · Retorno: [issues](https://github.com/Suilui1/text-schwaerzen-plus/issues)

## Android com Obtainium

A versão Android é anexada a cada lançamento como **APK**. Quem não quiser publicar
pelo Google usa o [Obtainium](https://github.com/ImranR98/Obtainium): um aplicativo
gratuito que lê os lançamentos do GitHub e mantém o aplicativo atualizado a partir de lá.

1. Instale o **Obtainium** uma vez (APK das versões do próprio Obtainium).
2. No Obtainium, toque em **+** e cole este endereço:
   `https://github.com/Suilui1/text-schwaerzen-plus`
3. Toque em **Adicionar**, instale a versão encontrada — pronto.

A partir daí, o Obtainium avisa de cada nova versão, baixa e instala. O aplicativo é
assinado com uma chave fixa, então a atualização funciona sem desinstalar.

**Observação:** se o aparelho ainda tiver uma versão de teste muito antiga, assinada com
outra chave, ela precisa ser removida **uma vez**. O Obtainium avisa na instalação.
