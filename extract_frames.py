from PIL import Image
import os


def extract_frames(gif_path, output_folder, step=5, size=(32, 32)):
    """
    Extracts frames from an animated GIF and saves them as PNGs.
    This is useful for animating favicons using JavaScript.
    """
    os.makedirs(output_folder, exist_ok=True)

    try:
        img = Image.open(gif_path)
    except FileNotFoundError:
        print(f"Error: Could not find {gif_path}")
        return

    frame_count = 0
    # We extract every 'step' frame to keep the number of images small
    for i in range(0, getattr(img, "n_frames", 1), step):
        img.seek(i)
        frame = img.convert("RGBA")
        frame = frame.resize(size)

        output_path = os.path.join(output_folder, f"frame{frame_count}.png")
        frame.save(output_path)
        frame_count += 1

    print(f"Successfully extracted {frame_count} frames to {output_folder}")


if __name__ == "__main__":
    # Paths for BookWise AI project
    # Assuming script is run from project root
    GIF_PATH = os.path.join("static", "favicon.gif")
    OUTPUT_FOLDER = os.path.join("static", "favicon_frames")

    extract_frames(GIF_PATH, OUTPUT_FOLDER)
