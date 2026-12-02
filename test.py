import threading
import time
import os
from PIL import Image
import numpy as np
from concurrent.futures import ThreadPoolExecutor
import pandas as pd

# Define the function to process and preprocess images
def preprocess_image(image_path, target_size=(128, 128)):
    try:
        # Open the image
        img = Image.open(image_path)
        
        # Resize image
        img_resized = img.resize(target_size)
        
        # Normalize image
        img_array = np.array(img_resized) / 255.0
        
        return img, img_resized, img_array
    except Exception as e:
        print(f"Error preprocessing image {image_path}: {e}")
        return None, None, None

# Define the function to process images
def process_image(image_path, processed_path):
    try:
        original_img, processed_img, img_array = preprocess_image(image_path)
        
        if original_img is not None and processed_img is not None:
            # Save the processed image to the processed_images directory
            processed_image_path = os.path.join(processed_path, os.path.basename(image_path))
            processed_img.save(processed_image_path)
            print(f"Processed {image_path}")
            
            original_size = original_img.size
            processed_size = processed_img.size
            original_mean = np.array(original_img).mean()
            processed_mean = img_array.mean()
            
            return (image_path, original_size, processed_size, original_mean, processed_mean)
        else:
            return (image_path, None, None, None, None)
    except Exception as e:
        print(f"Error processing {image_path}: {e}")
        return (image_path, None, None, None, None)

def process_images_sequentially(image_paths, processed_path):
    start_time = time.time()
    
    image_info_list = []
    # Process images one by one (Sequential processing)
    for image_path in image_paths:
        image_info = process_image(image_path, processed_path)
        if image_info is not None:
            image_info_list.append(image_info)

    end_time = time.time()
    elapsed_time_sequential = end_time - start_time
    print('---------------------------------Sequential processing------------------------------------------------')
    print(f"Sequential processing time: {elapsed_time_sequential:.2f} seconds")
    print("---------------------------------Sequential processing------------------------------------------------")

    return image_info_list, elapsed_time_sequential

def process_images_parallel(image_paths, processed_path):
    start_time = time.time()

    image_info_list = []
    # Use ThreadPoolExecutor to process images in parallel
    with ThreadPoolExecutor() as executor:
        futures = [executor.submit(process_image, image_path, processed_path) for image_path in image_paths]
        
        # Collect results as they complete
        for future in futures:
            try:
                result = future.result()
                if result is not None:
                    image_info_list.append(result)
            except Exception as e:
                print(f"Error in thread: {e}")

    end_time = time.time()
    elapsed_time_parallel = end_time - start_time
    print("---------------------------------Parallel processing------------------------------------------------")
    print(f"Parallel processing time: {elapsed_time_parallel:.2f} seconds")
    print("---------------------------------Parallel processing------------------------------------------------")

    return image_info_list, elapsed_time_parallel

def save_image_info_to_excel(image_info_list_sequential, image_info_list_parallel, elapsed_time_sequential, elapsed_time_parallel, file_name='image_processing_info.xlsx'):
    data = {
        'Image Path': [],
        'Original Size': [],
        'Processed Size': [],
        'Original Mean': [],
        'Processed Mean': [],
        'Processing Type': []
    }

    for info in image_info_list_sequential:
        data['Image Path'].append(info[0])
        data['Original Size'].append(info[1])
        data['Processed Size'].append(info[2])
        data['Original Mean'].append(info[3])
        data['Processed Mean'].append(info[4])
        data['Processing Type'].append('Sequential')

    for info in image_info_list_parallel:
        data['Image Path'].append(info[0])
        data['Original Size'].append(info[1])
        data['Processed Size'].append(info[2])
        data['Original Mean'].append(info[3])
        data['Processed Mean'].append(info[4])
        data['Processing Type'].append('Parallel')

    df = pd.DataFrame(data)
    df.loc[len(df.index)] = ['Total', '', '', '', '', 'Sequential: {:.2f} s, Parallel: {:.2f} s'.format(elapsed_time_sequential, elapsed_time_parallel)]
    df.to_excel(file_name, index=False)

def main():
    image_path = r"C:\Users\CHEDI\Desktop\resize\Pothole_Image_Data"
    processed_path = os.path.join(image_path, 'processed_images')

    # Ensure the processed_images directory exists
    if not os.path.exists(processed_path):
        os.makedirs(processed_path)

    # List of image file paths
    image_paths = [os.path.join(image_path, image) for image in os.listdir(image_path) if image.endswith(('png', 'jpg', 'jpeg'))]

    # Process images sequentially
    image_info_list_sequential, elapsed_time_sequential = process_images_sequentially(image_paths, processed_path)

    # Process images in parallel
    image_info_list_parallel, elapsed_time_parallel = process_images_parallel(image_paths, processed_path)

    # Save the image processing information to an Excel file
    save_image_info_to_excel(image_info_list_sequential, image_info_list_parallel, elapsed_time_sequential, elapsed_time_parallel)

if __name__ == "__main__":
    main()
