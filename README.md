# ComfyUI SaveImagePlusPrompt

Eine eigenständige Save-Node für ComfyUI, inspiriert von **LayerUtility: SaveImagePlus V2**
aus [ComfyUI_LayerStyle_Advance](https://github.com/chflame163/ComfyUI_LayerStyle_Advance)
(MIT-Lizenz, danke an chflame163).

**Zusatzfunktion:** Der zur Generierung verwendete Textprompt wird als `.txt`-Datei
mit **exakt demselben Dateinamen** wie das Bild im **gleichen Ordner** gespeichert.

Beispiel: Wird das Bild als `comfyui_0007.jpg` gespeichert, entsteht daneben
automatisch `comfyui_0007.txt` mit dem Prompt-Inhalt.

## Installation

1. Diesen Ordner nach `ComfyUI/custom_nodes/` kopieren (oder dort klonen):
   ```
   git clone https://github.com/DEIN_BENUTZERNAME/ComfyUI_SaveImagePlusPrompt.git
   ```
2. ComfyUI neu starten. Es werden keine zusätzlichen Pakete benötigt.

## Verwendung

Die Node heißt **"Save Image Plus (with Prompt TXT)"** (Kategorie: image).

- `images`: Bildeingang wie bei jeder Save-Node.
- `prompt_text` (optional): Hier den Textprompt als String anschließen –
  z. B. von einer Text-Node, oder vom `text`-Widget der *CLIP Text Encode*-Node
  (Rechtsklick auf die Node → *Convert widget to input* → `text`), das dann
  sowohl zum CLIP Text Encode als auch hierher verkabelt wird.
- `custom_path`: Eigener Zielordner. Leer = Standard-Output-Ordner von ComfyUI.
- `filename_prefix`: Dateinamen-Präfix, darf Unterordner enthalten (`projekt/bild`).
  `%date` und `%time` werden durch Datum/Uhrzeit ersetzt.
- `timestamp`: Optional Zeitstempel im Dateinamen (None / second / millisecond).
- `format`: `jpg` oder `png`.
- `quality`: Bildqualität 10–100.
- `dpi`: DPI-Wert der Bilddatei.
- `meta_data`: Workflow-Metadaten in PNG einbetten (nur bei PNG).
- `save_workflow_as_json`: Zusätzlich den Workflow als `.json` daneben speichern.
- `preview`: Vorschau im ComfyUI-Fenster anzeigen.

Die Node erkennt vorhandene Bilder im Zielordner und zählt die laufende Nummer
weiter (`_0001`, `_0002`, …). Die TXT-Datei ignoriert alle vorhandenen Dateien
und verwendet stur denselben Namen wie das gerade gespeicherte Bild.

---

*English summary: A standalone ComfyUI save node (inspired by SaveImagePlus V2
from ComfyUI_LayerStyle_Advance) that additionally saves the generation prompt
as a `.txt` file with the same filename as the image, in the same folder.*
