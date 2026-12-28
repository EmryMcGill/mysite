from datetime import datetime
from pathlib import Path
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

# Enable HEIC support in Pillow
register_heif_opener()


def get_date_taken(img: Image.Image) -> datetime | None:
  exif = img.getexif()
  if not exif:
    return None

  # 0x8769 is the ExifOffset IFD where camera timestamps live
  exif_ifd = exif.get_ifd(0x8769)
  date_str = exif_ifd.get(36867) or exif_ifd.get(36868) or exif.get(306)

  if date_str:
    try:
      return datetime.strptime(date_str.strip(), "%Y:%m:%d %H:%M:%S")
    except ValueError:
      return None
  return None


def process_images(input_dir: str, output_dir: str, quality: int = 92):
  in_path = Path(input_dir)
  out_path = Path(output_dir)
  out_path.mkdir(parents=True, exist_ok=True)

  valid_exts = {".jpg", ".jpeg", ".heic"}

  for file_path in in_path.iterdir():
    if file_path.suffix.lower() not in valid_exts:
      continue

    with Image.open(file_path) as img:
      date_taken = get_date_taken(img)
      exif_bytes = img.info.get("exif")

      # Apply EXIF orientation so converted portraits don't rotate sideways
      img = ImageOps.exif_transpose(img)

      # Ensure RGB mode before saving as JPEG
      if img.mode != "RGB":
        img = img.convert("RGB")

      dest_file = out_path / f"{file_path.stem}.jpg"

      # Preserve original EXIF metadata in the saved JPEG
      save_kwargs = {"quality": quality}
      if exif_bytes:
        save_kwargs["exif"] = exif_bytes

      img.save(dest_file, "JPEG", **save_kwargs)

      date_display = (
          date_taken.strftime("%Y-%m-%d %H:%M:%S")
          if date_taken
          else "No EXIF date"
      )
      print(f"Saved: {dest_file.name} | Taken: {date_display}")


# Example usage
process_images(input_dir="./photos3", output_dir="./converted_jpegs")
