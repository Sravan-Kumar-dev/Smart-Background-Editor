# IMPORT LIBRARIES
import cv2
import os
import mediapipe as mp
import numpy as np
import matplotlib.pyplot as plt

# MediaPipe Tasks
from mediapipe.tasks.python import vision
from mediapipe.tasks.python import BaseOptions

# LOAD IMAGE FUNCTION
def load_image(image_path):

    # Read image using OpenCV
    img = cv2.imread(image_path)

    # Check whether image exists
    if img is None:
        raise FileNotFoundError(
            f"Image not found: {image_path}"
        )

    # Convert BGR → RGB
    img_rgb = cv2.cvtColor(
        img,
        cv2.COLOR_BGR2RGB
    )

    return img_rgb

# TEST FUNCTION

img_rgb = load_image(
    "images/person.jpg"
)

print(img_rgb.shape)


# DETECT IMAGE ORIENTATION

def detect_orientation(img):

    # Extract height and width
    height, width = img.shape[:2]

    # Compare dimensions
    if height > width:
        return "Portrait"

    else:
        return "Landscape"

img_rgb = load_image(
    "images/person.jpg"
)

orientation = detect_orientation(
    img_rgb
)

print("Image Type :", orientation)



# GET AVAILABLE BACKGROUNDS


def get_backgrounds(orientation):

    # Create folder path
    folder_path = f"backgrounds/{orientation.lower()}"

    # Get all image files
    backgrounds = os.listdir(folder_path)

    return backgrounds

backgrounds = get_backgrounds(
    orientation
)

print(backgrounds)



# SHOW BACKGROUND MENU

def show_backgrounds(backgrounds):

    print(f"\nDetected Orientation : {orientation}")
    print("\nRecommended Backgrounds:\n")

    for index, bg in enumerate(backgrounds, start=1):
        print(f"{index}. {bg}")

show_backgrounds(backgrounds)



# SELECT BACKGROUND

def select_background(backgrounds):

    choice = int(
        input("\nEnter Background Choice : ")
    )

    selected_bg = backgrounds[choice - 1]

    return selected_bg

selected_bg = select_background(
    backgrounds
)

print(
    f"\nSelected : {selected_bg}"
)



# LOAD BACKGROUND

def load_background(
    orientation,
    background_name
):

    bg_path = (
        f"backgrounds/"
        f"{orientation.lower()}/"
        f"{background_name}"
    )

    bg = cv2.imread(bg_path)

    bg = cv2.cvtColor(
        bg,
        cv2.COLOR_BGR2RGB
    )

    return bg

bg_img = load_background(
    orientation,
    selected_bg
)

print(bg_img.shape)



# CREATE SEGMENTER

def create_segmenter():

    MODEL_PATH = (
        "models/"
        "selfie_multiclass_256x256.tflite"
    )

    options = vision.ImageSegmenterOptions(

        base_options=BaseOptions(
            model_asset_path=MODEL_PATH
        ),

        running_mode=vision.RunningMode.IMAGE,

        output_category_mask=True
    )

    segmenter = (
        vision.ImageSegmenter
        .create_from_options(options)
    )

    return segmenter



# GENERATE PERSON MASK

def generate_mask(
    segmenter,
    img_rgb
):

    # Convert image to MediaPipe format
    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=img_rgb
    )

    # Run segmentation
    segmentation_result = (
        segmenter.segment(mp_image)
    )

    # Extract category mask
    category_mask = (
        segmentation_result.category_mask
    )

    # Convert to NumPy
    mask = category_mask.numpy_view()

    # Create binary person mask
    person_mask = mask > 0

    # Convert mask to 3 channels
    mask_3d = np.repeat(
        person_mask,
        3,
        axis=2
    )

    return mask_3d

segmenter = create_segmenter()

mask_3d = generate_mask(
    segmenter,
    img_rgb
)

print(mask_3d.shape)



# BLUR BACKGROUND

def blur_background(
    img_rgb,
    mask_3d
):

    # Create blurred version
    blurred_img = cv2.GaussianBlur(
        img_rgb,
        (55, 55),
        0
    )

    # Keep person sharp
    blur_output = np.where(
        mask_3d,
        img_rgb,
        blurred_img
    )

    return blur_output

blur_output = blur_background(
    img_rgb,
    mask_3d
)

print(
    "Background Blur Successful"
)



# REPLACE BACKGROUND

def replace_background(
    img_rgb,
    bg_img,
    mask_3d
):

    # Resize background
    bg_img = cv2.resize(
        bg_img,
        (
            img_rgb.shape[1],
            img_rgb.shape[0]
        )
    )

    # Replace background
    replaced_output = np.where(
        mask_3d,
        img_rgb,
        bg_img
    )

    return replaced_output

replaced_output = replace_background(
    img_rgb,
    bg_img,
    mask_3d
)

print(
    "Background Replacement Successful"
)


# DISPLAY IMAGE

def display_image(
    image,
    title
):

    plt.figure(
        figsize=(8,8)
    )

    plt.imshow(image)

    plt.title(title)

    plt.axis("off")

    plt.show()



# SAVE OUTPUT

def save_output(
    output_img,
    filename
):

    # Convert RGB → BGR
    output_bgr = cv2.cvtColor(
        output_img,
        cv2.COLOR_RGB2BGR
    )

    cv2.imwrite(
        f"outputs/{filename}",
        output_bgr
    )

    print(
        f"{filename} Saved Successfully"
    )

save_output(
    blur_output,
    "blur_output.jpg"
)

save_output(
    replaced_output,
    "replaced_output.jpg"
)



# MAIN APPLICATION

def main():

    print("=" * 40)
    print(" SMART BACKGROUND EDITOR ")
    print("=" * 40)

    # Load image
    img_rgb = load_image(
        "images/person.jpg"
    )

    # Detect orientation
    orientation = detect_orientation(
        img_rgb
    )

    print(
        f"\nDetected Orientation : {orientation}"
    )

    print("\nCreating Segmenter...")

    # Create segmenter
    segmenter = create_segmenter()

    print("Generating Mask...")

    # Generate mask
    mask_3d = generate_mask(
        segmenter,
        img_rgb
    )

    # Select effect
    print("\nSelect Effect")
    print("1. Blur Background")
    print("2. Replace Background")

    effect_choice = int(
        input("\nEnter Choice : ")
    )

    # BLUR MODE
    # ====================================

    if effect_choice == 1:

        output = blur_background(
            img_rgb,
            mask_3d
        )

        display_image(
            output,
            "Blur Output"
        )

        save_output(
            output,
            "blur_output.jpg"
        )

    # ====================================
    # REPLACE MODE
    # ====================================

    elif effect_choice == 2:

        # Get recommended backgrounds
        backgrounds = get_backgrounds(
            orientation
        )

        # Show menu
        show_backgrounds(
            backgrounds
        )

        # User selects background
        selected_bg = select_background(
            backgrounds
        )

        # Load selected background
        bg_img = load_background(
            orientation,
            selected_bg
        )

        # Replace background
        output = replace_background(
            img_rgb,
            bg_img,
            mask_3d
        )

        display_image(
            output,
            "Replacement Output"
        )

        save_output(
            output,
            "replaced_output.jpg"
        )

    else:

        print("\nInvalid Choice")
        return

    print(
        "\nProject Completed Successfully!"
    )


# START APPLICATION
# ====================================

if __name__ == "__main__":

    main()