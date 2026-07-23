# ComfyUI_SaveImagePlusPrompt
#
# Eine eigenstaendige Save-Node, inspiriert von "LayerUtility: SaveImagePlus V2"
# aus https://github.com/chflame163/ComfyUI_LayerStyle_Advance (MIT-Lizenz).
# Zusatzfunktion: Der verwendete Textprompt wird als TXT-Datei mit exakt dem
# gleichen Dateinamen wie das Bild im gleichen Ordner gespeichert.

import os
import re
import json
import datetime

import numpy as np
from PIL import Image
from PIL.PngImagePlugin import PngInfo

import folder_paths


def _replace_tokens(text: str, now: datetime.datetime) -> str:
    """Ersetzt %date und %time wie im Original-Plugin."""
    text = text.replace("%date", now.strftime("%Y-%m-%d"))
    text = text.replace("%time", now.strftime("%H-%M-%S"))
    return text


class SaveImagePlusPrompt:

    def __init__(self):
        self.output_dir = folder_paths.get_output_directory()
        self.temp_dir = folder_paths.get_temp_directory()

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE",),
                "custom_path": ("STRING", {"default": ""}),
                "filename_prefix": ("STRING", {"default": "comfyui"}),
                "timestamp": (["None", "second", "millisecond"],),
                "format": (["jpg", "png"],),
                "quality": ("INT", {"default": 80, "min": 10, "max": 100, "step": 1}),
                "dpi": ("INT", {"default": 300, "min": 72, "max": 1200, "step": 1}),
                "meta_data": ("BOOLEAN", {"default": False}),
                "save_workflow_as_json": ("BOOLEAN", {"default": False}),
                "preview": ("BOOLEAN", {"default": True}),
            },
            "optional": {
                "prompt_text": ("STRING", {"forceInput": True}),
            },
            "hidden": {
                "prompt": "PROMPT",
                "extra_pnginfo": "EXTRA_PNGINFO",
            },
        }

    RETURN_TYPES = ()
    FUNCTION = "save_image_plus_prompt"
    OUTPUT_NODE = True
    CATEGORY = "image"

    def save_image_plus_prompt(self, images, custom_path, filename_prefix, timestamp,
                               format, quality, dpi, meta_data, save_workflow_as_json,
                               preview, prompt_text="", prompt=None, extra_pnginfo=None):

        now = datetime.datetime.now()

        # ------------------------------------------------------------------
        # Zielordner bestimmen
        # ------------------------------------------------------------------
        custom_path = _replace_tokens(custom_path.strip(), now)
        filename_prefix = _replace_tokens(filename_prefix.strip(), now)

        # Der Prefix darf Unterordner enthalten (z.B. "projekt/bild")
        sub_dir, base_name = os.path.split(filename_prefix)
        if base_name == "":
            base_name = "comfyui"

        if custom_path != "":
            output_dir = os.path.join(custom_path, sub_dir)
        else:
            output_dir = os.path.join(self.output_dir, sub_dir)

        os.makedirs(output_dir, exist_ok=True)

        # ------------------------------------------------------------------
        # Optionaler Zeitstempel im Dateinamen
        # ------------------------------------------------------------------
        if timestamp == "second":
            base_name = f'{base_name}_{now.strftime("%Y-%m-%d_%H-%M-%S")}'
        elif timestamp == "millisecond":
            base_name = f'{base_name}_{now.strftime("%Y-%m-%d_%H-%M-%S")}_{now.microsecond // 1000:03d}'

        results = []

        for image in images:
            # Tensor -> PIL-Bild
            img_array = 255.0 * image.cpu().numpy()
            img = Image.fromarray(np.clip(img_array, 0, 255).astype(np.uint8))

            # ------------------------------------------------------------------
            # Laufende Nummer bestimmen: Der Ordner wird nach vorhandenen
            # Dateien mit dem Muster "<praefix>_<nummer>.<endung>" durchsucht.
            # Die hoechste gefundene Nummer wird uebernommen und mit derselben
            # Stellenzahl weitergezaehlt (z.B. _00435 -> _00436).
            # TXT- und JSON-Dateien werden dabei ignoriert, damit fehlende
            # Begleitdateien die Bild-Nummerierung nicht durcheinanderbringen.
            # ------------------------------------------------------------------
            pattern = re.compile(
                re.escape(base_name) + r"_(\d+)\.(png|jpg|jpeg|webp)$",
                re.IGNORECASE,
            )
            max_counter = 0
            digits = None
            for existing in os.listdir(output_dir):
                m = pattern.match(existing)
                if m:
                    num = int(m.group(1))
                    if num >= max_counter:
                        max_counter = num
                        digits = len(m.group(1))
            if digits is None:
                digits = 5  # Standard-Stellenzahl, falls der Ordner noch leer ist

            counter = max_counter + 1
            while True:
                file_stem = f"{base_name}_{counter:0{digits}d}"
                image_file_name = os.path.join(output_dir, f"{file_stem}.{format}")
                if not os.path.exists(image_file_name):
                    break
                counter += 1

            # ------------------------------------------------------------------
            # Bild speichern
            # ------------------------------------------------------------------
            if format == "png":
                png_info = None
                if meta_data:
                    png_info = PngInfo()
                    if prompt is not None:
                        png_info.add_text("prompt", json.dumps(prompt))
                    if extra_pnginfo is not None:
                        for key in extra_pnginfo:
                            png_info.add_text(key, json.dumps(extra_pnginfo[key]))
                img.save(image_file_name, pnginfo=png_info,
                         compress_level=int((100 - quality) / 10), dpi=(dpi, dpi))
            else:
                if img.mode == "RGBA":
                    img = img.convert("RGB")
                img.save(image_file_name, quality=quality, dpi=(dpi, dpi))

            # ------------------------------------------------------------------
            # NEU: Prompt als TXT mit identischem Dateinamen speichern.
            # Es wird stur derselbe Name wie beim gerade gespeicherten Bild
            # verwendet - eine evtl. vorhandene TXT wird ueberschrieben.
            # ------------------------------------------------------------------
            if prompt_text is not None and str(prompt_text).strip() != "":
                txt_file_name = os.path.splitext(image_file_name)[0] + ".txt"
                with open(txt_file_name, "w", encoding="utf-8") as f:
                    f.write(str(prompt_text))

            # ------------------------------------------------------------------
            # Optional: Workflow als JSON daneben speichern
            # ------------------------------------------------------------------
            if save_workflow_as_json and extra_pnginfo is not None and "workflow" in extra_pnginfo:
                json_file_name = os.path.splitext(image_file_name)[0] + ".json"
                with open(json_file_name, "w", encoding="utf-8") as f:
                    json.dump(extra_pnginfo["workflow"], f, indent=2)

            # ------------------------------------------------------------------
            # Vorschau im ComfyUI-Fenster
            # ------------------------------------------------------------------
            if preview:
                try:
                    rel = os.path.relpath(image_file_name, self.output_dir)
                    if not rel.startswith(".."):
                        # Datei liegt im normalen Output-Ordner
                        results.append({
                            "filename": os.path.basename(image_file_name),
                            "subfolder": os.path.dirname(rel),
                            "type": "output",
                        })
                    else:
                        raise ValueError("outside output dir")
                except ValueError:
                    # Datei liegt ausserhalb -> Vorschau-Kopie in den Temp-Ordner
                    os.makedirs(self.temp_dir, exist_ok=True)
                    preview_name = f"sipp_{now.strftime('%H%M%S%f')}_{counter:04d}.png"
                    img.save(os.path.join(self.temp_dir, preview_name))
                    results.append({
                        "filename": preview_name,
                        "subfolder": "",
                        "type": "temp",
                    })

        return {"ui": {"images": results}}


NODE_CLASS_MAPPINGS = {
    "SaveImagePlusPrompt": SaveImagePlusPrompt,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "SaveImagePlusPrompt": "Save Image Plus (with Prompt TXT)",
}
