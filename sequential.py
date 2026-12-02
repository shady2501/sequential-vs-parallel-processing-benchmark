from PIL import Image
import os
import time

# Define the image path and processed path
image_path = r"C:\Users\CHEDI\Desktop\resize\Pothole_Image_Data"
processed_path = os.path.join(image_path, 'processed_images')

# Ensure the processed_images directory exists
if not os.path.exists(processed_path):
    os.makedirs(processed_path)

# Function to process images
def process_images(image_path):
    try:
        with Image.open(image_path) as img:
            # Resize the image
            img = img.resize((100, 100))
            # Save the processed image to the processed_images directory
            processed_image_path = os.path.join(processed_path, os.path.basename(image_path))
            img.save(processed_image_path)
            print(f"Processed {image_path}")
    except Exception as e:
        print(f"Error processing {image_path}: {e}")

elapsed_time_sequential = 0

# Main function to process images sequentially
def main():
    global elapsed_time_sequential
    start_time = time.time()  # Start time for measuring execution

    # List of image file paths
    dataset = [os.path.join(image_path, image) for image in os.listdir(image_path) if image.endswith(('png', 'jpg', 'jpeg'))]

    # Process images one by one
    for image in dataset:
        process_images(image)

    end_time = time.time()  # End time for measuring execution
    elapsed_time_sequential=end_time - start_time
    print(f"Sequential processing time: {elapsed_time_sequential:.2f} seconds")

if __name__ == '__main__':
    main()

