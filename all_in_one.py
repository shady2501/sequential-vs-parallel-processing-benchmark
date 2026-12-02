import threading
import time
import os
from PIL import Image
from concurrent.futures import ThreadPoolExecutor


# Define the function to process images
def process_image(image_path, processed_path):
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





def process_images_sequentially(image_paths, processed_path):
    start_time = time.time()

    # Process images one by one (Sequential processing)
    for image_path in image_paths:
        process_image(image_path, processed_path)

    end_time = time.time()
    elapsed_time_sequential = end_time - start_time
    print('---------------------------------Sequential processing------------------------------------------------')
    print(f"Sequential processing time: {elapsed_time_sequential:.2f} seconds")
    print("---------------------------------Sequential processing------------------------------------------------")

def process_images_parallel(image_paths, processed_path):
    start_time = time.time()

    # Use ThreadPoolExecutor to process images in parallel
    with ThreadPoolExecutor() as executor:
        futures = [executor.submit(process_image, image_path, processed_path) for image_path in image_paths]
        
        # Wait for all threads to complete
        for future in futures:
            try:
                future.result()
            except Exception as e:
                print(f"Error in thread: {e}")

    end_time = time.time()
    elapsed_time_parallel = end_time - start_time
    print("---------------------------------Parallel processing------------------------------------------------")
    print(f"Parallel processing time: {elapsed_time_parallel:.2f} seconds")
    print("---------------------------------Parallel processing------------------------------------------------")


def main():
    image_path = r"C:\Users\CHEDI\Desktop\resize\Pothole_Image_Data"
    processed_path = os.path.join(image_path, 'processed_images')

    # Ensure the processed_images directory exists
    if not os.path.exists(processed_path):
        os.makedirs(processed_path)

    # List of image file paths
    image_paths = [os.path.join(image_path, image) for image in os.listdir(image_path) if image.endswith(('png', 'jpg', 'jpeg'))]

    # Create threads for sequential and parallel processing
    thread_sequential = threading.Thread(target=process_images_sequentially, args=(image_paths, processed_path))
    thread_parallel = threading.Thread(target=process_images_parallel, args=(image_paths, processed_path))

    # Start both threads
    thread_sequential.start()
    thread_parallel.start()

    # Wait for both threads to finish
    thread_sequential.join()
    thread_parallel.join()

if __name__ == "__main__":
    main()