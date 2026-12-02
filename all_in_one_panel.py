import tkinter as tk
from tkinter import Label, Button, Frame, Canvas
from PIL import Image, ImageTk
import threading
import time
import os
from concurrent.futures import ThreadPoolExecutor

class ImageProcessorApp:
    def __init__(self, master):
        self.master = master
        master.title("Image Processing Visualization")

        self.label = Label(master, text="Image Processing Visualization")
        self.label.pack()

        # Frame for displaying times and buttons
        self.control_frame = Frame(master)
        self.control_frame.pack()

        # Labels to display processing times
        self.elapsed_time_label_sequential = Label(self.control_frame, text="Sequential processing time: N/A")
        self.elapsed_time_label_sequential.pack(side="left", padx=20)

        self.elapsed_time_label_parallel = Label(self.control_frame, text="Parallel processing time: N/A")
        self.elapsed_time_label_parallel.pack(side="right", padx=20)

        self.elapsed_time_label_difference = Label(master, text="Difference in processing time: N/A")
        self.elapsed_time_label_difference.pack()

        self.process_button = Button(master, text="Start Processing", command=self.start_processing)
        self.process_button.pack(pady=10)

        # Frames for displaying images
        self.image_frame_sequential = Frame(master)
        self.image_frame_sequential.pack(side="left", padx=20)

        self.image_frame_parallel = Frame(master)
        self.image_frame_parallel.pack(side="right", padx=20)

        # Canvas for images
        self.canvas_sequential = Canvas(self.image_frame_sequential, width=200, height=200)
        self.canvas_sequential.pack()

        self.canvas_parallel = Canvas(self.image_frame_parallel, width=200, height=200)
        self.canvas_parallel.pack()

    def start_processing(self):
        self.process_button.config(state="disabled")
        # Start threads for sequential and parallel processing
        threading.Thread(target=self.process_images_sequentially).start()
        threading.Thread(target=self.process_images_parallel).start()

    def process_images_sequentially(self):
        start_time = time.time()

        # Define paths
        image_path = r"C:\Users\CHEDI\Desktop\resize\Pothole_Image_Data"
        processed_path = os.path.join(image_path, 'processed_images')
        if not os.path.exists(processed_path):
            os.makedirs(processed_path)

        image_paths = [os.path.join(image_path, image) for image in os.listdir(image_path) if image.endswith(('png', 'jpg', 'jpeg'))]

        for image_path in image_paths:
            self.process_image(image_path, processed_path)
            self.update_image_display(image_path, self.canvas_sequential)
            self.master.update()

        end_time = time.time()
        self.elapsed_time_sequential = end_time - start_time
        self.elapsed_time_label_sequential.config(text=f"Sequential processing time: {self.elapsed_time_sequential:.2f} seconds")
        self.calculate_difference()

    def process_images_parallel(self):
        start_time = time.time()

        # Define paths
        image_path = r"C:\Users\CHEDI\Desktop\resize\Pothole_Image_Data"
        processed_path = os.path.join(image_path, 'processed_images')
        if not os.path.exists(processed_path):
            os.makedirs(processed_path)

        image_paths = [os.path.join(image_path, image) for image in os.listdir(image_path) if image.endswith(('png', 'jpg', 'jpeg'))]

        with ThreadPoolExecutor() as executor:
            futures = [executor.submit(self.process_image, image_path, processed_path) for image_path in image_paths]

            for future in futures:
                try:
                    image_path = future.result()  # Get the result of processing
                    self.update_image_display(image_path, self.canvas_parallel)
                except Exception as e:
                    print(f"Error in thread: {e}")

        end_time = time.time()
        self.elapsed_time_parallel = end_time - start_time
        self.elapsed_time_label_parallel.config(text=f"Parallel processing time: {self.elapsed_time_parallel:.2f} seconds")
        self.calculate_difference()

    def calculate_difference(self):
        if hasattr(self, 'elapsed_time_sequential') and hasattr(self, 'elapsed_time_parallel'):
            difference = self.elapsed_time_sequential - self.elapsed_time_parallel
            self.elapsed_time_label_difference.config(text=f"Difference in processing time: {difference:.2f} seconds")

    def process_image(self, image_path, processed_path):
        try:
            with Image.open(image_path) as img:
                img = img.resize((100, 100))
                processed_image_path = os.path.join(processed_path, os.path.basename(image_path))
                img.save(processed_image_path)
                return image_path  # Return the path to display image later
        except Exception as e:
            print(f"Error processing {image_path}: {e}")
            return None

    def update_image_display(self, image_path, canvas):
        try:
            img = Image.open(image_path)
            img = img.resize((200, 200))
            img_tk = ImageTk.PhotoImage(img)
            canvas.create_image(0, 0, anchor=tk.NW, image=img_tk)
            canvas.image = img_tk  # Keep a reference to avoid garbage collection
        except Exception as e:
            print(f"Error displaying image {image_path}: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ImageProcessorApp(root)
    root.mainloop()
