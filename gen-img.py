import glob
import re
from PIL import Image, ImageOps


def natural_key(text):
  return [int(c) if c.isdigit() else c.lower() for c in re.split(r"(\d+)", text)]


images = sorted(glob.glob("./photos/*"), key=natural_key, reverse=True)

for image in images:
  with Image.open(image) as img:
    # Apply EXIF orientation so portrait photos don't get swapped width/height
    img = ImageOps.exif_transpose(img)
    width, height = img.size
    ratio = round(width / height, 4)

  print(f'<a href="{image}"><img src="{image}" alt="photo" /></a>')
