from pathlib import Path as P
from PIL import Image, ImageDraw, ImageFont
import json as j

BG_COLOR = '#FFFFFF'
TEXT_COLOR = '#000000'
FONT_SCALE = 2 / 3

def BLANK_MANIFEST(name, desc=""):
    return {
        "manifest_version": 3,
        "name": name,
        "version": "1.0",
        "description": desc,
        "permissions": [
            "tabs",
            "windows",
            "storage",
            "nativeMessaging",
            "activeTab",
            "favicon"
        ],
        "background": {
            "service_worker": "background.js"
        },
        "action": {
            "default_icon": {
                "16": "icon16.png"
            }
        },
        "icons": {
            "16": "icon16.png",
            "32": "icon32.png",
            "48": "icon48.png",
            "128": "icon128.png"
        }
    }

def png_rule(text, text_color, bg_color, img_size=(256, 256), font_size=100, output="output.png"):
    img = Image.new("RGB", img_size, bg_color)
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype("arial.ttf", font_size)
    bbox = draw.textbbox((0, 0), text, font=font)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((img_size[0] - w) / 2, (img_size[1] - h) / 2), text, fill=text_color, font=font)
    img.save(output)

def manifest_rule(base_dir, name):
    with open(base_dir / 'manifest.json', 'w') as f:
        j.dump(BLANK_MANIFEST(name), f, indent=4)

def html_rule(base_dir: P, name):
    with open(base_dir / 'app.html', 'w', encoding='utf-8') as f:
        f.write(f'''<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8" />
    <title>{name}</title>
    <link rel="stylesheet" href="main.css">
</head>

<body>

    <h2>{name}</h2>


    <script src="main.js">

    </script>
</body>

</html>''')

def css_rule(base_dir: P):
    with open(base_dir / 'app.css', 'w') as f:
        f.write('''
        body {
            font-family: sans-serif;
            background: #202020;
            color: white;
            margin: 0;
        }

        h2 {
            margin: 20px 0 0 24px;
        }''')

script_dir = P(__file__).parent
working_base_dir = script_dir.parent

with open(script_dir / 'scheme.txt', 'r', encoding='utf-8') as f:
    text = f.read()
lines = text.split('\n')

if ':' in lines[0]:
    project_name, icon_text = lines[0].split(':')
    base_directory = working_base_dir / project_name
    base_directory.mkdir(parents=True, exist_ok=True)

for line in lines[1:]:
    print(line)
    if line.startswith('/'):
        dir_path = base_directory / line.lstrip('/')
        dir_path.mkdir(parents=True, exist_ok=True)
        continue  # Directory line done, skip to next line

    extension = [line]
    if ',' in line:
        extension = []
        file_iterations = line.split(',')
        base_name = file_iterations[0]
        suffix = file_iterations[-1]
        for iteration in file_iterations[1:-1]:
            extension.append((base_name, iteration, suffix))

    for item in extension:
        if isinstance(item, tuple):
            if '.png' in item[-1]:
                dim = int(item[1])
                print(dim)
                output_path = base_directory / ''.join(item)
                output_path.parent.mkdir(parents=True, exist_ok=True)
                png_rule(icon_text, TEXT_COLOR, BG_COLOR,
                         img_size=(dim, dim), font_size=dim*FONT_SCALE,
                         output=output_path)
                continue

        if item == 'manifest.json':
            manifest_rule(base_directory, project_name)
            continue

        if item == 'app.html':
            html_rule(base_directory, project_name)
            continue

        new_file = base_directory / item
        if new_file.exists():
            if new_file.is_dir():
                continue
        else:
            new_file.parent.mkdir(parents=True, exist_ok=True)
            new_file.touch()

