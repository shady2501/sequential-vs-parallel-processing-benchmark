from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import os
import time

# Define the process_images function
image_path=r"C:\Users\CHEDI\Desktop\resize\Pothole_Image_Data"
processed_path = os.path.join(image_path, 'processed_images')

# Ensure processed_images directory exists
if not os.path.exists(processed_path):
    os.makedirs(processed_path)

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

elapsed_time_paralell_threading = 0

# Main function to process images concurrently
def main():
    global elapsed_time_paralell_threading
    start_time = time.time()
    # List of image file paths
    #image_folder = 'images'  # Folder containing images
    dataset = [os.path.join(image_path, image) for image in os.listdir(image_path) if image.endswith(('png', 'jpg', 'jpeg'))]

    # Create a directory for processed images if it doesn't exist
    #if not os.path.exists('processed_images'):
        #os.makedirs('processed_images')

    # Use ThreadPoolExecutor to process images in parallel
    with ThreadPoolExecutor() as executor:
        futures = [executor.submit(process_images, image) for image in dataset]

        # Optionally, gather results or handle exceptions
        for future in futures:
            try:
                future.result()  # We can collect results or check for exceptions here
            except Exception as e:
                print(f"Error in thread: {e}")
    end_time=time.time()
    elapsed_time_paralell_threading = end_time - start_time
    print(f"Sequential processing time: {elapsed_time_paralell_threading:.2f} seconds")
if __name__ == '__main__':
    main()
